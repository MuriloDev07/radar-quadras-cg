from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class CheckInCreate(BaseModel):
    nickname: str = Field(..., min_length=2, max_length=50, examples=["Murilo"])
    players_count: int = Field(default=1, ge=1, le=30, examples=[4])


class CheckInResponse(BaseModel):
    id: int
    court_id: int
    nickname: str
    players_count: int
    created_at: datetime
    expires_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CourtStatusResponse(BaseModel):
    court_id: int
    court_name: str
    status: Literal["Livre", "Movimentado", "Lotado"]
    active_players: int
    active_checkins_count: int
