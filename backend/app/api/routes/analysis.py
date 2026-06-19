from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.crud import analysis as crud_analysis
from app.crud import incident as crud_incident
from app.models.user import User
from app.schemas.analysis import AnalysisOut, AnalyzeRequest, AnalyzeResult
from app.services.ai.analyzer import analyze_incident

router = APIRouter(prefix="/analysis", tags=["analysis"])


@router.post("/analyze", response_model=AnalyzeResult)
def analyze(
    payload: AnalyzeRequest, _: User = Depends(get_current_user)
) -> AnalyzeResult:
    """Stateless analysis — exactly the {title, description} → result contract."""
    result = analyze_incident(payload.title, payload.description)
    return AnalyzeResult(
        category=result["category"],
        severity=result["severity"],
        confidence=result["confidence"],
        summary=result["summary"],
        recommended_actions=result["recommended_actions"],
    )


@router.post("/incident/{incident_id}", response_model=AnalysisOut)
def analyze_incident_route(
    incident_id: int,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
) -> object:
    obj = crud_incident.incident.get(db, incident_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Incident not found")
    if not crud_incident.incident.can_access(current, obj):
        raise HTTPException(status_code=403, detail="Not allowed")
    result = analyze_incident(obj.title, obj.description)
    return crud_analysis.analysis.upsert_for_incident(db, obj.id, result)
