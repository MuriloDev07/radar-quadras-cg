from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class CourtBase(BaseModel):
    name: str = Field(
        ..., min_length=3, max_length=120, examples=["Quadra do Parque da Criança"]
    )
    neighborhood: str = Field(..., min_length=2, max_length=80, examples=["Catolé"])
    sport_type: str = Field(..., min_length=2, max_length=50, examples=["basquete"])
    latitude: float = Field(..., ge=-90, le=90, examples=[-7.2246])
    longitude: float = Field(..., ge=-180, le=180, examples=[-35.8771])
    is_covered: bool = Field(default=False, examples=[False])


class CourtCreate(CourtBase):
    pass


class CourtResponse(CourtBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CourtMapResponse(CourtResponse):
    status: Literal["Livre", "Movimentado", "Lotado"]
    active_players: int
    open_reports_count: int
