#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# Container entrypoint: wait for DB → migrate → (optional) seed → run API.
# ---------------------------------------------------------------------------
set -e

echo "==> Waiting for PostgreSQL ..."
python -m scripts.wait_for_db

echo "==> Running Alembic migrations ..."
alembic upgrade head

if [ "${SEED_ON_START:-false}" = "true" ]; then
  echo "==> Seeding demo data (idempotent) ..."
  python -m scripts.seed || echo "!! Seed failed or already present — continuing."
fi

echo "==> Starting FastAPI (uvicorn) on :8000 ..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers "${UVICORN_WORKERS:-1}"
