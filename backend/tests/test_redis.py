def test_map_cache_aside_and_normalization(client, clear_redis):
    client.post(
        "/courts/",
        json={
            "name": "Quadra do Parque da Criança",
            "neighborhood": "Bodocongó",
            "sport_type": "basquete",
            "latitude": -7.2108,
            "longitude": -35.9145,
            "is_covered": True,
        },
    )
    assert clear_redis.get("courts:map:all:all") is None

    response = client.get("/courts/map")
    assert response.status_code == 200
    assert clear_redis.get("courts:map:all:all") is not None
    assert clear_redis.ttl("courts:map:all:all") > 0

    response_hit = client.get("/courts/map")
    assert response_hit.status_code == 200
    assert clear_redis.get("courts:map:all:all") is not None


def test_cache_invalidation_on_create_and_resolve(client, clear_redis):
    client.get("/courts/map")
    response = client.post(
        "/courts/",
        json={
            "name": "Quadra do Parque da Criança",
            "neighborhood": "Bodocongó",
            "sport_type": "basquete",
            "latitude": -7.2108,
            "longitude": -35.9145,
            "is_covered": True,
        },
    )
    assert clear_redis.get("courts:map:all:all") is None

    court_id = response.json()["id"]
    client.get("/courts/map")
    report = client.post(
        f"/courts/{court_id}/reports",
        json={
            "category": "iluminacao",
            "description": "Refletor norte queimado.",
        },
    )
    assert clear_redis.get("courts:map:all:all") is None
    client.get("/courts/map")

    report_id = report.json()["id"]
    client.patch(f"/courts/reports/{report_id}/resolve")
    assert clear_redis.get("courts:map:all:all") is None

    client.get("/courts/map")
    report_unexistent = client.patch("/courts/reports/999/resolve")
    assert report_unexistent.status_code == 404
    assert clear_redis.get("courts:map:all:all") is not None


def test_idempotency_checkin(client):
    court = client.post(
        "/courts/",
        json={
            "name": "Quadra do Parque da Criança",
            "neighborhood": "Bodocongó",
            "sport_type": "basquete",
            "latitude": -7.2108,
            "longitude": -35.9145,
            "is_covered": True,
        },
    )
    court_id = court.json()["id"]
    response_1 = client.post(
        f"/courts/{court_id}/checkin",
        json={"nickname": "Hytalo", "players_count": 4},
        headers={"Idempotency-Key": "checkin-abc"},
    )

    response_2 = client.post(
        f"/courts/{court_id}/checkin",
        json={"nickname": "Hytalo", "players_count": 4},
        headers={"Idempotency-Key": "checkin-abc"},
    )
    assert response_1.status_code == 201
    assert response_2.status_code == 409


def test_idempotency_report(client):
    court = client.post(
        "/courts/",
        json={
            "name": "Quadra do Parque da Criança",
            "neighborhood": "Bodocongó",
            "sport_type": "basquete",
            "latitude": -7.2108,
            "longitude": -35.9145,
            "is_covered": True,
        },
    )

    court_id = court.json()["id"]
    response_1 = client.post(
        f"/courts/{court_id}/reports",
        json={
            "category": "iluminacao",
            "description": "Dois refletores do lado sul estão queimados.",
        },
        headers={"Idempotency-Key": "report-xyz"},
    )

    response_2 = client.post(
        f"/courts/{court_id}/reports",
        json={
            "category": "iluminacao",
            "description": "Dois refletores do lado sul estão queimados.",
        },
        headers={"Idempotency-Key": "report-xyz"},
    )
    assert response_1.status_code == 201
    assert response_2.status_code == 409


def test_rate_limit_reports(client, clear_redis):
    court = client.post(
        "/courts/",
        json={
            "name": "Quadra do Parque da Criança",
            "neighborhood": "Bodocongó",
            "sport_type": "basquete",
            "latitude": -7.2108,
            "longitude": -35.9145,
            "is_covered": True,
        },
    )

    court_id = court.json()["id"]
    categorys = [
        "iluminacao",
        "trave quebrada",
        "infiltracao",
        "buraco na quadra",
        "cesta caida",
        "sem traves",
    ]
    idempotency_keys = ["abc", "def", "fgh", "ijk", "lmn", "opq"]

    for i in range(6):
        response = client.post(
            f"/courts/{court_id}/reports",
            json={
                "category": categorys[i],
                "description": "Dois refletores do lado sul estão queimados.",
            },
            headers={"Idempotency-Key": f"report-{idempotency_keys[i]}"},
        )
    assert response.status_code == 429
    keys = clear_redis.keys("ratelimit:reports:*")
    assert len(keys) == 1
    assert clear_redis.ttl(keys[0]) > 0
