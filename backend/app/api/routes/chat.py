from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.crud import conversation as crud_conversation
from app.crud import document as crud_document
from app.models.user import User
from app.schemas.chat import (
    ChatReply,
    ConversationCreate,
    ConversationDetail,
    ConversationOut,
    MessageCreate,
)
from app.services.ai.analyzer import chat_reply
from app.services.rag import rag_service

router = APIRouter(prefix="/chat", tags=["chat"])


def _owned_conversation(db: Session, conversation_id: int, user: User):
    convo = crud_conversation.conversation.get(db, conversation_id)
    if not convo or convo.user_id != user.id:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return convo


@router.post("/conversations", response_model=ConversationOut)
def create_conversation(
    payload: ConversationCreate,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
) -> object:
    title = payload.title or ("Document chat" if payload.kind == "document" else "New conversation")
    return crud_conversation.conversation.create(
        db,
        {
            "user_id": current.id,
            "title": title,
            "kind": payload.kind,
            "document_id": payload.document_id,
        },
    )


@router.get("/conversations", response_model=list[ConversationOut])
def list_conversations(
    db: Session = Depends(get_db), current: User = Depends(get_current_user)
) -> list[object]:
    return crud_conversation.conversation.list_for_user(db, user_id=current.id)


@router.get("/conversations/{conversation_id}", response_model=ConversationDetail)
def get_conversation(
    conversation_id: int,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
) -> object:
    convo = _owned_conversation(db, conversation_id, current)
    return convo


@router.get("/conversations/{conversation_id}/messages")
def get_messages(
    conversation_id: int,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    convo = _owned_conversation(db, conversation_id, current)
    return crud_conversation.conversation.messages(db, convo.id)


@router.post("/conversations/{conversation_id}/messages", response_model=ChatReply)
def send_message(
    conversation_id: int,
    payload: MessageCreate,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
) -> ChatReply:
    convo = _owned_conversation(db, conversation_id, current)

    # persist the user's message
    crud_conversation.conversation.add_message(
        db, conversation_id=convo.id, role="user", content=payload.content
    )

    sources: list[str] = []
    if convo.kind == "document" and convo.document_id:
        # Document-grounded reply via RAG.
        doc = crud_document.document.get(db, convo.document_id)
        if not doc:
            raise HTTPException(status_code=404, detail="Linked document not found")
        answer_text, sources = rag_service.answer(doc.id, payload.content)
    else:
        # General assistant reply using full history + active pack persona.
        history = [
            {"role": m.role, "content": m.content}
            for m in crud_conversation.conversation.messages(db, convo.id)
        ]
        answer_text = chat_reply(history)

    reply = crud_conversation.conversation.add_message(
        db, conversation_id=convo.id, role="assistant", content=answer_text
    )
    return ChatReply(conversation_id=convo.id, reply=reply, sources=sources)
