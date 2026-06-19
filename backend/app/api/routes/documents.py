from __future__ import annotations

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.crud import document as crud_document
from app.models.user import User
from app.schemas.document import DocumentAnswer, DocumentAsk, DocumentOut
from app.services.rag import rag_service

router = APIRouter(prefix="/documents", tags=["documents"])


def _owned_document(db: Session, document_id: int, user: User):
    doc = crud_document.document.get(db, document_id)
    if not doc or doc.owner_id != user.id:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc


@router.post("/upload", response_model=DocumentOut, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
) -> object:
    name = (file.filename or "").lower()
    if not name.endswith(".pdf") and file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    path = rag_service.save_upload(contents, file.filename or "document.pdf")
    doc = crud_document.document.create(
        db,
        {
            "owner_id": current.id,
            "filename": file.filename or "document.pdf",
            "content_type": file.content_type or "application/pdf",
            "size_bytes": len(contents),
            "collection": "pending",
            "num_chunks": 0,
            "status": "processing",
        },
    )
    collection = rag_service.collection_name_for(doc.id)
    try:
        n = rag_service.ingest(doc.id, path)
        crud_document.document.update(
            db,
            doc,
            {
                "collection": collection,
                "num_chunks": n,
                "status": "ready" if n > 0 else "failed",
            },
        )
    except Exception as exc:  # noqa: BLE001
        crud_document.document.update(db, doc, {"collection": collection, "status": "failed"})
        raise HTTPException(status_code=500, detail=f"Failed to process PDF: {exc}")

    db.refresh(doc)
    return doc


@router.get("", response_model=list[DocumentOut])
def list_documents(
    db: Session = Depends(get_db), current: User = Depends(get_current_user)
) -> list[object]:
    return crud_document.document.list_for_user(db, owner_id=current.id)


@router.get("/{document_id}", response_model=DocumentOut)
def get_document(
    document_id: int,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
) -> object:
    return _owned_document(db, document_id, current)


@router.post("/{document_id}/ask", response_model=DocumentAnswer)
def ask_document(
    document_id: int,
    payload: DocumentAsk,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
) -> DocumentAnswer:
    doc = _owned_document(db, document_id, current)
    if doc.status != "ready":
        raise HTTPException(status_code=400, detail="Document is not ready for questions")
    answer_text, sources = rag_service.answer(doc.id, payload.question)
    return DocumentAnswer(answer=answer_text, sources=sources)


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    doc = _owned_document(db, document_id, current)
    rag_service.delete(doc.id)
    crud_document.document.remove(db, doc.id)
