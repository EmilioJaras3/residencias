from __future__ import annotations

from fastapi import APIRouter

from backend.db import mongo_db, neo4j_driver, pg_conn
from backend.models import HealthOut
from backend.repositories.relational import pending_count

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health", response_model=HealthOut)
def health():
    pg_ok = False
    mongo_ok = False
    neo_ok = False
    try:
        with pg_conn().cursor() as cur:
            cur.execute("SELECT 1")
        pg_ok = True
    except Exception:
        pass
    try:
        mongo_db().command("ping")
        mongo_ok = True
    except Exception:
        pass
    try:
        neo4j_driver().verify_connectivity()
        neo_ok = True
    except Exception:
        pass
    status = "ok" if (pg_ok and mongo_ok and neo_ok) else "degraded"
    try:
        pending = pending_count()
    except Exception:
        pending = None
        pg_ok = False
        status = "degraded"
    return HealthOut(status=status, postgres=pg_ok, mongo=mongo_ok, neo4j=neo_ok, pending_outbox=pending)

