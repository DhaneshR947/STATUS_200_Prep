from __future__ import annotations

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import relationship

from app.core.database import Base


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    filename = Column(String(255), nullable=False)
    content_type = Column(String(128), nullable=True)
    size_bytes = Column(Integer, nullable=False, default=0)
    # Chroma collection that stores this document's embeddings.
    collection = Column(String(128), nullable=False)
    num_chunks = Column(Integer, nullable=False, default=0)
    # status: processing | ready | failed
    status = Column(
        String(32), nullable=False, default="processing", server_default="processing"
    )
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    owner = relationship("User", back_populates="documents")
    conversations = relationship("Conversation", back_populates="document")
