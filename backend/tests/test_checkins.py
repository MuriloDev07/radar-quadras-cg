from datetime import UTC, datetime, timedelta

from app.models.checkin import CheckIn


def _create_sample_court(client, name: str = "Quadra Central UEPB") -> int:
    response = client.post(
        "/courts/",
        json={
            "name": name,
            "neighborhood": "Bodocongó",
            "sport_type": "basquete",
            "latitude": -7.2108,
            "longitude": -35.9145,
            "is_covered": True,
        },
    )
    assert response.status_code == 201
    return response.json()["id"]


def test_court_status_transitions_from_free_to_busy_and_crowded(client):
    court_id = _create_sample_court(client)

    # 1. Inicialmente sem check-ins -> Livre
    status_free = client.get(f"/courts/{court_id}/status")
    assert status_free.status_code == 200
    assert status_free.json() == {
        "court_id": court_id,
        "court_name": "Quadra Central UEPB",
        "status": "Livre",
        "active_players": 0,
        "active_checkins_count": 0,
    }

    # 2. Adiciona 4 jogadores -> Movimentado (1 a 9 jogadores)
    res1 = client.post(
        f"/courts/{court_id}/checkin",
        json={"nickname": "Murilo", "players_count": 4},
    )
    assert res1.status_code == 201

    status_busy = client.get(f"/courts/{court_id}/status")
    assert status_busy.status_code == 200
    assert status_busy.json()["status"] == "Movimentado"
    assert status_busy.json()["active_players"] == 4
    assert status_busy.json()["active_checkins_count"] == 1

    # 3. Adiciona mais 6 jogadores (total 10) -> Lotado (>= 10 jogadores)
    res2 = client.post(
        f"/courts/{court_id}/checkin",
        json={"nickname": "Bento", "players_count": 6},
    )
    assert res2.status_code == 201

    status_crowded = client.get(f"/courts/{court_id}/status")
    assert status_crowded.status_code == 200
    assert status_crowded.json()["status"] == "Lotado"
    assert status_crowded.json()["active_players"] == 10
    assert status_crowded.json()["active_checkins_count"] == 2


def test_duplicate_active_checkin_returns_conflict(client):
    court_id = _create_sample_court(client, name="Quadra Parque da Criança")

    first = client.post(
        f"/courts/{court_id}/checkin",
        json={"nickname": "Cauã", "players_count": 2},
    )
    assert first.status_code == 201

    # Mesmo apelido (case-insensitive) enquanto check-in está ativo -> 409
    duplicate = client.post(
        f"/courts/{court_id}/checkin",
        json={"nickname": "cauã", "players_count": 1},
    )
    assert duplicate.status_code == 409
    assert "check-in ativo" in duplicate.json()["detail"]


def test_expired_checkin_is_ignored_and_allows_recheckin(client, db_session):
    court_id = _create_sample_court(client, name="Quadra Açude Velho")

    # Insere um check-in já expirado diretamente no banco de teste
    expired_checkin = CheckIn(
        court_id=court_id,
        nickname="Guilherme",
        players_count=8,
        created_at=datetime.now(UTC) - timedelta(hours=3),
        expires_at=datetime.now(UTC) - timedelta(hours=1),
    )
    db_session.add(expired_checkin)
    db_session.commit()

    # Status deve ignorar o check-in expirado -> Livre
    status_res = client.get(f"/courts/{court_id}/status")
    assert status_res.status_code == 200
    assert status_res.json()["status"] == "Livre"
    assert status_res.json()["active_players"] == 0

    # Como o anterior expirou, Guilherme pode fazer novo check-in
    new_checkin = client.post(
        f"/courts/{court_id}/checkin",
        json={"nickname": "Guilherme", "players_count": 3},
    )
    assert new_checkin.status_code == 201


def test_checkin_and_status_for_nonexistent_court_return_404(client):
    checkin_res = client.post(
        "/courts/999999/checkin",
        json={"nickname": "Jogador", "players_count": 1},
    )
    assert checkin_res.status_code == 404

    status_res = client.get("/courts/999999/status")
    assert status_res.status_code == 404
