from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.main import app

client = TestClient(app)


def test_health_returns_ok():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "radar-quadras-api",
        "environment": settings.ENVIRONMENT,
    }

def test_get_db_generator_yields_and_closes_session():
    db_gen = get_db()
    session = next(db_gen)
    assert isinstance(session, Session)
    db_gen.close()