from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.court import Court
from app.schemas.checkin import CheckInCreate, CheckInResponse, CourtStatusResponse
from app.schemas.court import CourtCreate, CourtResponse
from app.services import checkin_service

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
            detail=f"A quadra '{payload.name}' já está cadastrada no bairro '{payload.neighborhood}'."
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
    neighborhood: str | None = Query(default=None, description="Filtrar por bairro (ex: Catolé)"),
    sport_type: str | None = Query(default=None, description="Filtrar por modalidade (ex: basquete)"),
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
    "/{court_id}",
    response_model=CourtResponse,
    summary="Buscar detalhes de uma quadra por ID",
)
def get_court(court_id: int, db: DbSession):
    court = db.get(Court, court_id)
    if not court:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Quadra com id {court_id} não encontrada."
        )
    return court

@router.post(
    "/{court_id}/checkin",
    response_model=CheckInResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar check-in em um quadra (expira em 2 horas)",
)
def register_court_checkin(court_id: int, payload: CheckInCreate, db: DbSession):
    court = db.get(Court, court_id)
    if not court:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Quadra com id {court_id} não encontrada."
        )
    return checkin_service.create_checkin(db=db, court_id=court_id, payload=payload)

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