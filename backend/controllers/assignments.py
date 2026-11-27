from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from backend.deps import get_current_user, require_roles
from backend.models import AssignmentCreate, AssignmentStatePatch
from backend.repositories.relational import list_asignaciones, get_asignacion, create_asignacion, update_asignacion_estado, delete_asignacion

router = APIRouter(prefix="/api/assignments", tags=["assignments"])


@router.get("")
def list_assignments(estudiante_id: str | None = None, proyecto_id: str | None = None, estado: str | None = None, user=Depends(get_current_user)):
    if user["rol"] == "ESTUDIANTE":
        estudiante_id = user["estudiante_id"]
    return list_asignaciones(estudiante_id, proyecto_id, estado)


@router.get("/{aid}")
def get_assignment(aid: str, user=Depends(get_current_user)):
    a = get_asignacion(aid)
    if a is None:
        raise HTTPException(404, "not found")
    if user["rol"] == "ESTUDIANTE" and a["estudiante_id"] != user["estudiante_id"]:
        raise HTTPException(403, "forbidden")
    return a


@router.post("")
def create_assignment(body: AssignmentCreate, user=Depends(get_current_user)):
    if user["rol"] not in ("COORDINACION", "ASESOR"):
        raise HTTPException(403, "forbidden")
    try:
        aid = create_asignacion(body.estudiante_id, body.proyecto_id, body.asesor_academico_id, body.asesor_empresa_id)
    except Exception as exc:
        raise HTTPException(400, str(exc))
    return {"id": aid}


@router.patch("/{aid}/state")
def patch_state(aid: str, body: AssignmentStatePatch, user=Depends(require_roles("COORDINACION"))):
    a = update_asignacion_estado(aid, body.estado)
    if a is None:
        raise HTTPException(404, "not found")
    return a


@router.delete("/{aid}")
def delete_assignment(aid: str, user=Depends(require_roles("COORDINACION"))):
    delete_asignacion(aid)
    return {"ok": True}

