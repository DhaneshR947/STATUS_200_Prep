from __future__ import annotations

from typing import Optional

from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models.chat_message import ChatMessage
from app.models.conversation import Conversation


class CRUDConversation(CRUDBase[Conversation]):
    def list_for_user(
        self, db: Session, *, user_id: int, kind: Optional[str] = None
    ) -> list[Conversation]:
        q = db.query(Conversation).filter(Conversation.user_id == user_id)
        if kind:
            q = q.filter(Conversation.kind == kind)
        return q.order_by(Conversation.created_at.desc()).all()

    def add_message(
        self, db: Session, *, conversation_id: int, role: str, content: str
    ) -> ChatMessage:
        msg = ChatMessage(conversation_id=conversation_id, role=role, content=content)
        db.add(msg)
        db.commit()
        db.refresh(msg)
        return msg

    def messages(self, db: Session, conversation_id: int) -> list[ChatMessage]:
        return (
            db.query(ChatMessage)
            .filter(ChatMessage.conversation_id == conversation_id)
            .order_by(ChatMessage.id.asc())
            .all()
        )


conversation = CRUDConversation(Conversation)
