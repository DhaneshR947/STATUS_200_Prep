from __future__ import annotations

from sqlalchemy import (
    JSON,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import relationship

from app.core.database import Base


class Analysis(Base):
    __tablename__ = "analyses"

    id = Column(Integer, primary_key=True, index=True)
    incident_id = Column(
        Integer,
        ForeignKey("incidents.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    category = Column(String(120), nullable=True)
    severity = Column(String(32), nullable=True)
    confidence = Column(Float, nullable=False, default=0.0)
    summary = Column(Text, nullable=False, default="")
    recommended_actions = Column(JSON, nullable=False, default=list)
    provider = Column(String(64), nullable=True)
    model = Column(String(120), nullable=True)
    raw = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    incident = relationship("Incident", back_populates="analysis")
