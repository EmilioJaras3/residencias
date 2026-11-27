from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from backend.deps import get_current_user
from backend.repositories.document import list_rubricas, get_rubrica

router = APIRouter(prefix="/api/rubrics", tags=["rubrics"])


@router.get("/{empresa_id}")
def get_rubricas(empresa_id: str, user=Depends(get_current_user)):
    doc = list_rubricas(empresa_id)
    if doc is None:
        raise HTTPException(404, "not found")
    return doc


@router.get("/{empresa_id}/{carrera_id}/{version}")
def get_rubrica_route(empresa_id: str, carrera_id: str, version: int, user=Depends(get_current_user)):
    r = get_rubrica(empresa_id, carrera_id, version)
    if r is None:
        raise HTTPException(404, "not found")
    return r

