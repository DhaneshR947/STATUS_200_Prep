from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.crud import analysis as crud_analysis
from app.crud import incident as crud_incident
from app.models.user import User
from app.schemas.incident import IncidentCreate, IncidentOut, IncidentUpdate
from app.services.ai.analyzer import analyze_incident

router = APIRouter(prefix="/incidents", tags=["incidents"])


@router.post("", response_model=IncidentOut, status_code=status.HTTP_201_CREATED)
def create_incident(
    payload: IncidentCreate,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
) -> object:
    data = payload.model_dump()
    data["reporter_id"] = None if payload.is_anonymous else current.id
    obj = crud_incident.incident.create(db, data)

    # Auto-run AI analysis and persist it (one-to-one with the incident).
    result = analyze_incident(obj.title, obj.description)
    crud_analysis.analysis.upsert_for_incident(db, obj.id, result)

    # Fill incident's own category/severity from AI when the reporter left them blank.
    updates = {}
    if not obj.category:
        updates["category"] = result.get("category")
    if not obj.severity:
        updates["severity"] = result.get("severity")
    if updates:
        crud_incident.incident.update(db, obj, updates)

    db.refresh(obj)
    return obj


@router.get("", response_model=list[IncidentOut])
def list_incidents(
    skip: int = 0,
    limit: int = Query(default=100, le=500),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    category: Optional[str] = None,
    severity: Optional[str] = None,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
) -> list[object]:
    return crud_incident.incident.list_for_user(
        db,
        user=current,
        skip=skip,
        limit=limit,
        status=status_filter,
        category=category,
        severity=severity,
    )


@router.get("/{incident_id}", response_model=IncidentOut)
def get_incident(
    incident_id: int,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
) -> object:
    obj = crud_incident.incident.get(db, incident_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Incident not found")
    if not crud_incident.incident.can_access(current, obj):
        raise HTTPException(status_code=403, detail="Not allowed")
    return obj


@router.patch("/{incident_id}", response_model=IncidentOut)
def update_incident(
    incident_id: int,
    payload: IncidentUpdate,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
) -> object:
    obj = crud_incident.incident.get(db, incident_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Incident not found")
    if not crud_incident.incident.can_access(current, obj):
        raise HTTPException(status_code=403, detail="Not allowed")
    return crud_incident.incident.update(db, obj, payload.model_dump(exclude_unset=True))


@router.delete("/{incident_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_incident(
    incident_id: int,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    obj = crud_incident.incident.get(db, incident_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Incident not found")
    if not crud_incident.incident.can_access(current, obj):
        raise HTTPException(status_code=403, detail="Not allowed")
    crud_incident.incident.remove(db, incident_id)
