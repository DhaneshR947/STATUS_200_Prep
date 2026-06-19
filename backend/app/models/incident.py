from __future__ import annotations

from sqlalchemy import (
    Boolean,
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


class Incident(Base):
    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True, index=True)
    reporter_id = Column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False, default="")
    # category / severity / status are plain strings driven by the active pack,
    # so themes can be swapped without a migration.
    category = Column(String(120), nullable=True, index=True)
    severity = Column(String(32), nullable=True, index=True)
    status = Column(
        String(32), nullable=False, default="open", server_default="open", index=True
    )
    location = Column(String(255), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    is_anonymous = Column(Boolean, nullable=False, default=False, server_default="false")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    reporter = relationship("User", back_populates="incidents")
    analysis = relationship(
        "Analysis", back_populates="incident", uselist=False, cascade="all, delete-orphan"
    )
