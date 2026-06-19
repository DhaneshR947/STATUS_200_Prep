from __future__ import annotations

from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models.document import Document


class CRUDDocument(CRUDBase[Document]):
    def list_for_user(self, db: Session, *, owner_id: int) -> list[Document]:
        return (
            db.query(Document)
            .filter(Document.owner_id == owner_id)
            .order_by(Document.created_at.desc())
            .all()
        )


document = CRUDDocument(Document)
