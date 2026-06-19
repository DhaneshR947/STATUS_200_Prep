from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class ChatMessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    role: str
    content: str
    created_at: datetime


class MessageCreate(BaseModel):
    content: str


class ConversationCreate(BaseModel):
    title: Optional[str] = None
    kind: str = "assistant"  # assistant | document
    document_id: Optional[int] = None


class ConversationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    kind: str
    document_id: Optional[int] = None
    created_at: datetime


class ConversationDetail(ConversationOut):
    messages: list[ChatMessageOut] = []


class ChatReply(BaseModel):
    conversation_id: int
    reply: ChatMessageOut
    sources: list[str] = []
