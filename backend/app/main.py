"""FastAPI application entrypoint."""
from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import (
    analysis,
    auth,
    chat,
    dashboard,
    documents,
    incidents,
    meta,
    users,
)
from app.core.config import settings
from app.prompts.packs import get_pack

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")

app = FastAPI(
    title=f"{settings.project_name} API",
    version="1.0.0",
    description=(
        "Theme-agnostic social-impact platform. The active prompt pack "
        f"('{settings.active_pack}') and AI provider ('{settings.ai_provider}') "
        "are configured via environment variables."
    ),
)

# Wide-open CORS — convenient for a Streamlit frontend during a hackathon.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for module in (auth, users, incidents, analysis, chat, documents, dashboard, meta):
    app.include_router(module.router)


@app.get("/health", tags=["health"])
def health() -> dict:
    pack = get_pack()
    return {
        "status": "ok",
        "pack": pack.key,
        "name": pack.name,
        "provider": settings.ai_provider,
    }


@app.get("/", tags=["health"])
def root() -> dict:
    pack = get_pack()
    return {
        "name": settings.project_name,
        "product": pack.name,
        "tagline": pack.tagline,
        "docs": "/docs",
    }
