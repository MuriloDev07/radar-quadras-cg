import json
from pathlib import Path

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import Base, SessionLocal, engine
from app.models.checkin import CheckIn  # noqa: F401
from app.models.court import Court
from app.models.report import Report  # noqa: F401
from app.schemas.court import CourtCreate

DEFAULT_SEED_FILE = Path(__file__).resolve().parent / "data" / "quadras_cg.json"


def seed_courts(db: Session, seed_file: Path = DEFAULT_SEED_FILE) -> int:
    raw_items = json.loads(seed_file.read_text(encoding="utf-8"))
    inserted_count = 0

    for item in raw_items:
        validated = CourtCreate(**item)
        exists = db.scalar(
            select(Court).where(
                func.lower(Court.name) == validated.name.strip().lower(),
                func.lower(Court.neighborhood)
                == validated.neighborhood.strip().lower(),
            )
        )
        if not exists:
            court = Court(
                name=validated.name.strip(),
                neighborhood=validated.neighborhood.strip(),
                sport_type=validated.sport_type.strip().lower(),
                latitude=validated.latitude,
                longitude=validated.longitude,
                is_covered=validated.is_covered,
            )
            db.add(court)
            inserted_count += 1

    db.commit()
    return inserted_count


def main() -> None:
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        inserted = seed_courts(db)
        print(f"Seed concluído: {inserted} nova(s) quadra(s) inserida(s).")


if __name__ == "__main__":  # pragma: no cover
    main()
