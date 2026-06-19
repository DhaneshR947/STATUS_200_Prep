from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class AnalysisBase(BaseModel):
    category: Optional[str] = None
    severity: Optional[str] = None
    confidence: float = 0.0
    summary: str = ""
    recommended_actions: list[str] = Field(default_factory=list)


class AnalysisOut(AnalysisBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    incident_id: int
    provider: Optional[str] = None
    model: Optional[str] = None
    created_at: datetime


class AnalyzeRequest(BaseModel):
    """Stateless analyze payload — exactly the shape the spec asks for."""

    title: str
    description: str = ""


class AnalyzeResult(BaseModel):
    category: str
    severity: str
    confidence: float
    summary: str
    recommended_actions: list[str] = Field(default_factory=list)
