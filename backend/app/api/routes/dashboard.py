from __future__ import annotations

from datetime import date, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Query, Session

from app.api.deps import get_current_user, require_admin
from app.core.database import get_db
from app.models.incident import Incident
from app.models.user import User
from app.prompts.packs import get_pack
from app.schemas.dashboard import DashboardStats, KPI, NamedCount, TimePoint

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

_OPEN_STATUSES = ["open", "triaged", "in_progress"]
_RESOLVED_STATUSES = ["resolved", "closed"]


def _scoped(db: Session, current: User, force_all: bool) -> Query:
    q = db.query(Incident)
    if not force_all and current.role != "admin":
        q = q.filter(Incident.reporter_id == current.id)
    return q


def _grouped_counts(base: Query, column) -> list[NamedCount]:
    rows = (
        base.with_entities(column, func.count(Incident.id))
        .group_by(column)
        .all()
    )
    out = [NamedCount(name=str(name or "Unspecified"), value=int(cnt)) for name, cnt in rows]
    return sorted(out, key=lambda x: x.value, reverse=True)


def _timeline(base: Query, days: int = 14) -> list[TimePoint]:
    rows = (
        base.with_entities(func.date(Incident.created_at).label("d"), func.count(Incident.id))
        .group_by("d")
        .all()
    )
    counts = {str(d): int(c) for d, c in rows}
    today = date.today()
    series: list[TimePoint] = []
    for i in range(days - 1, -1, -1):
        d = (today - timedelta(days=i)).isoformat()
        series.append(TimePoint(date=d, count=counts.get(d, 0)))
    return series


def _build_stats(db: Session, current: User, force_all: bool) -> DashboardStats:
    pack = get_pack()
    total = _scoped(db, current, force_all).count()
    open_count = _scoped(db, current, force_all).filter(Incident.status.in_(_OPEN_STATUSES)).count()
    high_crit = _scoped(db, current, force_all).filter(Incident.severity.in_(["high", "critical"])).count()
    resolved = _scoped(db, current, force_all).filter(Incident.status.in_(_RESOLVED_STATUSES)).count()
    rate = round(100.0 * resolved / total, 1) if total else 0.0

    kpis = [
        KPI(label="Total reports", value=total),
        KPI(label="Open", value=open_count, help="Open, triaged or in progress"),
        KPI(label="High / Critical", value=high_crit, help="Needs urgent attention"),
        KPI(label="Resolved", value=resolved),
        KPI(label="Resolution rate", value=f"{rate}%"),
    ]
    if force_all or current.role == "admin":
        kpis.append(KPI(label="Total users", value=db.query(User).count()))

    return DashboardStats(
        kpis=kpis,
        by_category=_grouped_counts(_scoped(db, current, force_all), Incident.category),
        by_severity=_grouped_counts(_scoped(db, current, force_all), Incident.severity),
        by_status=_grouped_counts(_scoped(db, current, force_all), Incident.status),
        timeline=_timeline(_scoped(db, current, force_all)),
        pack={
            "key": pack.key,
            "name": pack.name,
            "icon": pack.icon,
            "tagline": pack.tagline,
            "colors": pack.colors,
            "metrics": pack.dashboard_metrics,
            "severity_levels": pack.severity_levels,
            "categories": pack.categories,
        },
    )


@router.get("/stats", response_model=DashboardStats)
def stats(db: Session = Depends(get_db), current: User = Depends(get_current_user)) -> DashboardStats:
    return _build_stats(db, current, force_all=False)


@router.get("/admin", response_model=DashboardStats)
def admin_stats(db: Session = Depends(get_db), current: User = Depends(require_admin)) -> DashboardStats:
    return _build_stats(db, current, force_all=True)
