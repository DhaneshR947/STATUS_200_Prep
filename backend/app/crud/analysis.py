from __future__ import annotations

from typing import Any, Optional

from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models.analysis import Analysis


class CRUDAnalysis(CRUDBase[Analysis]):
    def get_by_incident(self, db: Session, incident_id: int) -> Optional[Analysis]:
        return db.query(Analysis).filter(Analysis.incident_id == incident_id).first()

    def upsert_for_incident(
        self, db: Session, incident_id: int, result: dict[str, Any]
    ) -> Analysis:
        """Create or replace the analysis for an incident from an analyzer result."""
        payload = {
            "incident_id": incident_id,
            "category": result.get("category"),
            "severity": result.get("severity"),
            "confidence": float(result.get("confidence", 0.0)),
            "summary": result.get("summary", ""),
            "recommended_actions": result.get("recommended_actions", []),
            "provider": result.get("provider"),
            "model": result.get("model"),
            "raw": result,
        }
        existing = self.get_by_incident(db, incident_id)
        if existing:
            for k, v in payload.items():
                setattr(existing, k, v)
            db.add(existing)
            db.commit()
            db.refresh(existing)
            return existing
        return self.create(db, payload)


analysis = CRUDAnalysis(Analysis)
