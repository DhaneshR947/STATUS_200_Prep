from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    filename: str
    content_type: Optional[str] = None
    size_bytes: int
    num_chunks: int
    status: str
    created_at: datetime


class DocumentAsk(BaseModel):
    question: str


class DocumentAnswer(BaseModel):
    answer: str
    sources: list[str] = []
