def _create_sample_court(client, name: str = "Quadra da Prata") -> int:
    response = client.post(
        "/courts/",
        json={
            "name": name,
            "neighborhood": "Prata",
            "sport_type": "volei",
            "latitude": -7.2189,
            "longitude": -35.8911,
            "is_covered": False,
        },
    )
    assert response.status_code == 201
    return response.json()["id"]


def test_create_list_and_resolve_court_report(client):
    court_id = _create_sample_court(client)

    # 1. Cria um reporte de infraestrutura
    create_res = client.post(
        f"/courts/{court_id}/reports",
        json={
            "category": "iluminacao",
            "description": "Refletor norte queimado.",
        },
    )
    assert create_res.status_code == 201
    report_data = create_res.json()
    report_id = report_data["id"]
    assert report_data["court_id"] == court_id
    assert report_data["category"] == "iluminacao"
    assert report_data["is_resolved"] is False

    # 2. Lista reportes em aberto (padrão include_resolved=False)
    open_list = client.get(f"/courts/{court_id}/reports")
    assert open_list.status_code == 200
    assert len(open_list.json()) == 1

    # 3. Marca o reporte como resolvido
    resolve_res = client.patch(f"/courts/reports/{report_id}/resolve")
    assert resolve_res.status_code == 200
    assert resolve_res.json()["is_resolved"] is True

    # 4. Lista padrão agora vem vazia
    after_resolve_open = client.get(f"/courts/{court_id}/reports")
    assert after_resolve_open.status_code == 200
    assert after_resolve_open.json() == []

    # 5. Lista com include_resolved=true traz o histórico resolvido
    all_reports = client.get(
        f"/courts/{court_id}/reports",
        params={"include_resolved": True},
    )
    assert all_reports.status_code == 200
    assert len(all_reports.json()) == 1
    assert all_reports.json()[0]["id"] == report_id


def test_duplicate_open_report_returns_conflict_until_resolved(client):
    court_id = _create_sample_court(client, name="Quadra Parque da Criança")
    payload = {
        "category": "estrutura",
        "description": "Aro da tabela sul está torto.",
    }

    first_res = client.post(f"/courts/{court_id}/reports", json=payload)
    assert first_res.status_code == 201
    report_id = first_res.json()["id"]

    # Mesmo reporte em aberto (case-insensitive) -> 409 Conflict
    duplicate_res = client.post(
        f"/courts/{court_id}/reports",
        json={**payload, "description": "aro da tabela sul está torto."},
    )
    assert duplicate_res.status_code == 409
    assert "alerta em aberto" in duplicate_res.json()["detail"]

    # Após resolver o primeiro, permite abrir um novo se o problema voltar
    client.patch(f"/courts/reports/{report_id}/resolve")
    reopen_res = client.post(f"/courts/{court_id}/reports", json=payload)
    assert reopen_res.status_code == 201


def test_report_endpoints_return_404_for_nonexistent_resources(client):
    create_res = client.post(
        "/courts/999999/reports",
        json={"category": "acesso", "description": "Portão fechado."},
    )
    assert create_res.status_code == 404

    list_res = client.get("/courts/999999/reports")
    assert list_res.status_code == 404

    resolve_res = client.patch("/courts/reports/999999/resolve")
    assert resolve_res.status_code == 404
