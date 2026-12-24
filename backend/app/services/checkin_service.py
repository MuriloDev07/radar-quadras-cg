from datetime import UTC, datetime

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.checkin import CheckIn
from app.models.court import Court
from app.schemas.checkin import CheckInCreate, CourtStatusResponse


def create_checkin(db: Session, court_id: int, payload: CheckInCreate) -> CheckIn:
    now = datetime.now(UTC)
    clean_nickname = payload.nickname.strip()

    existing_active_checkin = db.scalar(
        select(CheckIn).where(
            CheckIn.court_id == court_id,
            CheckIn.nickname.ilike(clean_nickname),
            CheckIn.expires_at > now,
        )
    )

    if existing_active_checkin:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Já existe um check-in ativo para '{clean_nickname}' nesta quadra.",
        )

    checkin = CheckIn(
        court_id=court_id,
        nickname=clean_nickname,
        players_count=payload.players_count,
    )
    db.add(checkin)
    db.commit()
    db.refresh(checkin)
    return checkin


def get_court_status(db: Session, court: Court) -> CourtStatusResponse:
    now = datetime.now(UTC)

    stmt = select(
        func.count(CheckIn.id),
        func.coalesce(func.sum(CheckIn.players_count), 0),
    ).where(
        CheckIn.court_id == court.id,
        CheckIn.expires_at > now,
    )

    active_checkins_count, active_players = db.execute(stmt).one()

    if active_players == 0:
        status_label = "Livre"
    elif active_players < 10:
        status_label = "Movimentado"
    else:
        status_label = "Lotado"

    return CourtStatusResponse(
        court_id=court.id,
        court_name=court.name,
        status=status_label,
        active_players=active_players,
        active_checkins_count=active_checkins_count,
    )
