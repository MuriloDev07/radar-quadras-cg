def test_create_court_success(client):
    payload = {
        "name": "Quadra do Parque da Criança",
        "neighborhood": "Catolé",
        "sport_type": "basquete",
        "latitude": -7.2246,
        "longitude": -35.8771,
        "is_covered": False,
    }

    response = client.post("/courts/", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert data["id"] is not None
    assert data["name"] == payload["name"]
    assert data["neighborhood"] == payload["neighborhood"]
    assert "created_at" in data


def test_create_duplicate_court_returns_conflict(client):
    payload = {
        "name": "Ginásio O Meninão",
        "neighborhood": "Dinamérica",
        "sport_type": "futsal",
        "latitude": -7.2351,
        "longitude": -35.9082,
        "is_covered": True,
    }

    first_response = client.post("/courts/", json=payload)
    assert first_response.status_code == 201

    duplicate_payload = {**payload, "name": "ginásio o meninão"}
    second_response = client.post("/courts/", json=duplicate_payload)

    assert second_response.status_code == 409
    assert "já está cadastrada" in second_response.json()["detail"]


def test_list_courts_with_filters(client):
    courts_data = [
        {
            "name": "Quadra Central UEPB",
            "neighborhood": "Bodocongó",
            "sport_type": "poliesportiva",
            "latitude": -7.2108,
            "longitude": -35.9145,
            "is_covered": True,
        },
        {
            "name": "Quadra Açude Velho",
            "neighborhood": "Centro",
            "sport_type": "basquete",
            "latitude": -7.2215,
            "longitude": -35.8832,
            "is_covered": False,
        },
    ]

    for court in courts_data:
        client.post("/courts/", json=court)

    # Sem filtros: retorna as duas
    all_res = client.get("/courts/")
    assert all_res.status_code == 200
    assert len(all_res.json()) == 2

    # Filtro por bairro
    bairro_res = client.get("/courts/", params={"neighborhood": "bodocongó"})
    assert bairro_res.status_code == 200
    assert len(bairro_res.json()) == 1
    assert bairro_res.json()[0]["name"] == "Quadra Central UEPB"

    # Filtro por modalidade
    sport_res = client.get("/courts/", params={"sport_type": "basquete"})
    assert sport_res.status_code == 200
    assert len(sport_res.json()) == 1
    assert sport_res.json()[0]["name"] == "Quadra Açude Velho"


def test_get_court_by_id_and_not_found(client):
    create_res = client.post(
        "/courts/",
        json={
            "name": "Quadra da Prata",
            "neighborhood": "Prata",
            "sport_type": "volei",
            "latitude": -7.2189,
            "longitude": -35.8911,
            "is_covered": False,
        },
    )
    court_id = create_res.json()["id"]

    get_res = client.get(f"/courts/{court_id}")
    assert get_res.status_code == 200
    assert get_res.json()["id"] == court_id

    not_found_res = client.get("/courts/999999")
    assert not_found_res.status_code == 404
