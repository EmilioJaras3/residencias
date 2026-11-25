from __future__ import annotations

from fastapi import APIRouter, Depends

from backend.app.deps import get_current_user, require_roles
from backend.app.repos.relational import list_outbox, pending_count
from backend.app.services import outbox as O

router = APIRouter(prefix="/api/outbox", tags=["outbox"])


@router.get("")
def list_events(status: str | None = None, user=Depends(require_roles("COORDINACION"))):
    return list_outbox(status)


@router.get("/pending-count")
def pending(user=Depends(get_current_user)):
    return {"pending": pending_count()}


@router.post("/run")
def run_dispatcher(user=Depends(require_roles("COORDINACION"))):
    return O.run_dispatcher()


@router.get("/diff")
def diff(user=Depends(require_roles("COORDINACION"))):
    return O.diff()


@router.post("/reconcile")
def reconcile(user=Depends(require_roles("COORDINACION"))):
    return O.reconcile()
