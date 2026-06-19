"""Block until PostgreSQL accepts connections (used by start.sh)."""
from __future__ import annotations

import sys
import time

from sqlalchemy import text

from app.core.database import engine


def main() -> int:
    for attempt in range(1, 61):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            print("==> Database is ready.")
            return 0
        except Exception as exc:  # noqa: BLE001
            print(f"    DB not ready (attempt {attempt}/60): {exc}")
            time.sleep(2)
    print("!! Database did not become ready in time.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
