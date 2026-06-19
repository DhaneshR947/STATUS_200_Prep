from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.analysis import AnalysisOut


class IncidentBase(BaseModel):
    title: str = Field(min_length=2, max_length=255)
    description: str = ""
    location: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    is_anonymous: bool = False


class IncidentCreate(IncidentBase):
    # Optional manual overrides; the AI fills these in when omitted.
    category: Optional[str] = None
    severity: Optional[str] = None


class IncidentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    severity: Optional[str] = None
    status: Optional[str] = None
    location: Optional[str] = None


class IncidentOut(IncidentBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    reporter_id: Optional[int] = None
    category: Optional[str] = None
    severity: Optional[str] = None
    status: str
    created_at: datetime
    updated_at: datetime
    analysis: Optional[AnalysisOut] = None
