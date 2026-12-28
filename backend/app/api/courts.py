import json
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status, Header
from sqlalchemy import select
from sqlalchemy.orm import Session

from redis.asyncio import Redis

from app.core.redis import get_redis
from app.core.database import get_db
from app.models.court import Court
from app.schemas.checkin import CheckInCreate, CheckInResponse, CourtStatusResponse
from app.schemas.court import CourtCreate, CourtMapResponse, CourtResponse
from app.schemas.report import ReportCreate, ReportResponse
from app.services import checkin_service, report_service

router = APIRouter(prefix="/courts", tags=["Quadras"])

DbSession = Annotated[Session, Depends(get_db)]


@router.post(
    "/",
    response_model=CourtResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Cadastrar uma nova quadra",
)
def create_court(payload: CourtCreate, db: DbSession):
    existing_court = db.scalar(
        select(Court).where(
            Court.name.ilike(payload.name.strip()),
            Court.neighborhood.ilike(payload.neighborhood.strip()),
        )
    )
    if existing_court:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"A quadra '{payload.name}' já está cadastrada no bairro '{payload.neighborhood}'.", # noqa: E501
        )

    new_court = Court(**payload.model_dump())
    db.add(new_court)
    db.commit()
    db.refresh(new_court)
    return new_court


@router.get(
    "/",
    response_model=list[CourtResponse],
    summary="Listar quadras com filtros opcionais",
)
def list_courts(
    db: DbSession,
    neighborhood: str | None = Query(
        default=None, description="Filtrar por bairro (ex: Catolé)"
    ),
    sport_type: str | None = Query(
        default=None, description="Filtrar por modalidade (ex: basquete)"
    ),
):
    stmt = select(Court)

    if neighborhood:
        stmt = stmt.where(Court.neighborhood.ilike(f"%{neighborhood}%"))
    if sport_type:
        stmt = stmt.where(Court.sport_type.ilike(f"%{sport_type}%"))

    stmt = stmt.order_by(Court.name.asc())
    courts = db.scalars(stmt).all()
    return courts


@router.get(
    "/map",
    response_model=list[CourtMapResponse],
    summary="Listar quadras com status em tempo real e contagem de alertas para o mapa",
)
async def list_courts_for_map(
    db: DbSession,
    neighborhood: str | None = Query(default=None, description="Filtrar por bairro"),
    sport_type: str | None = Query(default=None, description="Filtrar por modalidade"),
    redis: Redis = Depends(get_redis),
):
    n = neighborhood.strip().lower() if neighborhood else "all"
    s = sport_type.strip().lower() if sport_type else "all"
    cache_key = f"courts:map:{n}:{s}"
    
    cached = await redis.get(cache_key)
    if cached is not None:
        return json.loads(cached) 
    
    stmt = select(Court)

    if neighborhood:
        stmt = stmt.where(Court.neighborhood.ilike(f"%{neighborhood.strip()}%"))
    if sport_type:
        stmt = stmt.where(Court.sport_type.ilike(f"%{sport_type.strip()}%"))

    courts = db.scalars(stmt.order_by(Court.name)).all()

    result: list[CourtMapResponse] = []
    for court in courts:
        court_status = checkin_service.get_court_status(db=db, court=court)
        open_reports = report_service.list_court_reports(
            db=db, court_id=court.id, include_resolved=False
        )
        result.append(
            CourtMapResponse(
                id=court.id,
                name=court.name,
                neighborhood=court.neighborhood,
                sport_type=court.sport_type,
                latitude=court.latitude,
                longitude=court.longitude,
                is_covered=court.is_covered,
                created_at=court.created_at,
                status=court_status.status,
                active_players=court_status.active_players,
                open_reports_count=len(open_reports),
            )
        )
    payload = json.dumps([item.model_dump(mode="json") for item in result])
    await redis.set(cache_key, payload, ex=60)

    return result


@router.get(
    "/{court_id}",
    response_model=CourtResponse,
    summary="Buscar detalhes de uma quadra por ID",
)
def get_court(court_id: int, db: DbSession):
    court = db.get(Court, court_id)
    if not court:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Quadra com id {court_id} não encontrada.",
        )
    return court


@router.post(
    "/{court_id}/checkin",
    response_model=CheckInResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar check-in em um quadra (expira em 2 horas)",
)
async def register_court_checkin(court_id: int, payload: CheckInCreate, db: DbSession, redis: Redis = Depends(get_redis), idempotency_key: str | None = Header(default=None, alias="Idempotency-Key")):
    if idempotency_key:
        key = f"idempotency:checkin:{court_id}:{idempotency_key}"
        locked = await redis.set(key, "PROCESSING", nx=True, ex=30)
        if not locked:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Check-in já está sendo processado ou já foi registrado com esta Idempotency-Key."
            )
        
    court = db.get(Court, court_id)
    if not court:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Quadra com id {court_id} não encontrada.",
        )
    checkin = checkin_service.create_checkin(db=db, court_id=court_id, payload=payload)
    await redis.delete("courts:map:all:all")

    return checkin


@router.get(
    "/{court_id}/status",
    response_model=CourtStatusResponse,
    summary="Consultar status e lotação atual de uma quadra",
)
def read_court_status(court_id: int, db: DbSession):
    court = db.get(Court, court_id)
    if not court:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Quadra com id {court_id} não encontrada.",
        )
    return checkin_service.get_court_status(db=db, court=court)


@router.post(
    "/{court_id}/reports",
    response_model=ReportResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Reportar problema de infraestrutura em uma quadra",
)
async def create_court_report(court_id: int, payload: ReportCreate, db: DbSession, redis: Redis = Depends(get_redis), idempotency_key: str | None = Header(default=None, alias="Idempotency-Key")):
    if idempotency_key:
        key = f"idempontecy:reports:{court_id}:{idempotency_key}"
        locked = await redis.set(key, "PROCESSING", nx=True, ex=30)
        if not locked:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Report já está sendo processado ou já foi registrado com esta Idempotency-Key."
            )

    court = db.get(Court, court_id)
    if not court:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Quadra com id {court_id} não encontrada.",
        )
    report = report_service.create_report(db=db, court_id=court_id, payload=payload)
    await redis.delete("courts:map:all:all")

    return report


@router.get(
    "/{court_id}/reports",
    response_model=list[ReportResponse],
    summary="Listar problemas reportados em uma quadra",
)
def get_court_reports(
    court_id: int,
    db: DbSession,
    include_resolved: bool = Query(
        default=False, description="Incluir problemas já marcados como resolvidos"
    ),
):
    court = db.get(Court, court_id)
    if not court:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Quadra com id {court_id} não encontrada.",
        )
    return report_service.list_court_reports(
        db=db, court_id=court_id, include_resolved=include_resolved
    )


@router.patch(
    "/reports/{report_id}/resolve",
    response_model=ReportResponse,
    summary="Marcar um problema reportado como resolvido",
)
def resolve_court_report(report_id: int, db: DbSession):
    return report_service.resolve_report(db=db, report_id=report_id)
