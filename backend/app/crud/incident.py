from __future__ import annotations

from typing import Optional

from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models.incident import Incident
from app.models.user import User


class CRUDIncident(CRUDBase[Incident]):
    def list_for_user(
        self,
        db: Session,
        *,
        user: User,
        skip: int = 0,
        limit: int = 100,
        status: Optional[str] = None,
        category: Optional[str] = None,
        severity: Optional[str] = None,
    ) -> list[Incident]:
        q = db.query(Incident)
        if user.role != "admin":
            q = q.filter(Incident.reporter_id == user.id)
        if status:
            q = q.filter(Incident.status == status)
        if category:
            q = q.filter(Incident.category == category)
        if severity:
            q = q.filter(Incident.severity == severity)
        return q.order_by(Incident.created_at.desc()).offset(skip).limit(limit).all()

    def can_access(self, user: User, incident: Incident) -> bool:
        return user.role == "admin" or incident.reporter_id == user.id


incident = CRUDIncident(Incident)
