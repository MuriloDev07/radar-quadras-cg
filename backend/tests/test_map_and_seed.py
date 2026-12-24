from sqlalchemy.orm import sessionmaker

from app import seed
from app.seed import seed_courts


def test_seed_main_entrypoint(db_session, monkeypatch, capsys):
    test_engine = db_session.get_bind()
    TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

    monkeypatch.setattr(seed, "engine", test_engine)
    monkeypatch.setattr(seed, "SessionLocal", TestSessionLocal)

    seed.main()
    captured = capsys.readouterr()
    assert "Seed concluído" in captured.out


def test_seed_courts_is_idempotent(db_session):
    first_inserted = seed_courts(db_session)
    assert first_inserted == 12

    second_inserted = seed_courts(db_session)
    assert second_inserted == 0


def test_list_courts_for_map_consolidates_status_and_reports(client, db_session):
    seed_courts(db_session)

    map_res = client.get("/courts/map", params={"neighborhood": "Bodocongó"})
    assert map_res.status_code == 200
    courts = map_res.json()
    assert len(courts) == 2

    uepb_court = next(c for c in courts if "UEPB" in c["name"])
    assert uepb_court["status"] == "Livre"
    assert uepb_court["active_players"] == 0
    assert uepb_court["open_reports_count"] == 0

    court_id = uepb_court["id"]
    client.post(
        f"/courts/{court_id}/checkin",
        json={"nickname": "Murilo", "players_count": 5},
    )
    client.post(
        f"/courts/{court_id}/reports",
        json={"category": "iluminacao", "description": "Refletor piscando."},
    )

    updated_res = client.get("/courts/map", params={"sport_type": "basquete"})
    assert updated_res.status_code == 200
    updated_uepb = next(c for c in updated_res.json() if c["id"] == court_id)
    assert updated_uepb["status"] == "Movimentado"
    assert updated_uepb["active_players"] == 5
    assert updated_uepb["open_reports_count"] == 1
