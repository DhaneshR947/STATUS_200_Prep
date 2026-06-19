from __future__ import annotations

from typing import Any, Union

from pydantic import BaseModel


class KPI(BaseModel):
    label: str
    value: Union[int, float, str]
    help: str = ""


class NamedCount(BaseModel):
    name: str
    value: int


class TimePoint(BaseModel):
    date: str
    count: int


class DashboardStats(BaseModel):
    kpis: list[KPI]
    by_category: list[NamedCount]
    by_severity: list[NamedCount]
    by_status: list[NamedCount]
    timeline: list[TimePoint]
    pack: dict[str, Any]
