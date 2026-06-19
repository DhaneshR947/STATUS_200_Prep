from __future__ import annotations

from fastapi import APIRouter

from app.prompts.packs import get_pack, list_packs
from app.services.ai.factory import get_provider

router = APIRouter(prefix="/meta", tags=["meta"])


@router.get("/pack")
def active_pack() -> dict:
    """Branding + behaviour of the currently active pack (drives the UI theme)."""
    return get_pack().to_dict()


@router.get("/packs")
def all_packs() -> list[dict]:
    return list_packs()


@router.get("/provider")
def provider_info() -> dict:
    p = get_provider()
    return {"provider": p.name, "model": p.model, "available": p.is_available()}
