from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

ReportCategory = Literal["iluminacao", "estrutura", "piso", "acesso", "outros"]


class ReportCreate(BaseModel):
    category: ReportCategory = Field(..., examples=["iluminacao"])
    description: str = Field(
        ...,
        min_length=5,
        max_length=300,
        examples=["Dois refletores do lado norte estão queimados."],
    )


class ReportResponse(BaseModel):
    id: int
    court_id: int
    category: ReportCategory
    description: str
    is_resolved: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
