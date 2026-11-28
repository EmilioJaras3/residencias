from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from backend.deps import get_current_user, require_roles
from backend.models import AssignmentCreate, AssignmentStatePatch
from backend.repositories.relational import list_asignaciones, get_asignacion, create_asignacion, update_asignacion_estado, delete_asignacion

router = APIRouter(prefix="/api/assignments", tags=["assignments"])


@router.get("")
def list_assignments(estudiante_id: str | None = None, proyecto_id: str | None = None, estado: str | None = None, user=Depends(get_current_user)):
    role = user["rol"]
    if role == "ESTUDIANTE":
        if not user.get("estudiante_id"):
            raise HTTPException(403, {"code": "assignment_forbidden", "message": "No hay una identidad de estudiante asociada."})
        estudiante_id = user["estudiante_id"]
        return list_asignaciones(estudiante_id, proyecto_id, estado)
    if role == "ASESOR":
        if not user.get("asesor_id"):
            raise HTTPException(403, {"code": "assignment_forbidden", "message": "No hay una identidad de asesor asociada."})
        return list_asignaciones(None, proyecto_id, estado, user["asesor_id"])
    if role != "COORDINACION":
        raise HTTPException(403, {"code": "assignment_forbidden", "message": "No tiene permiso para consultar asignaciones."})
    return list_asignaciones(estudiante_id, proyecto_id, estado)


@router.get("/{aid}")
def get_assignment(aid: str, user=Depends(get_current_user)):
    a = get_asignacion(aid)
    if a is None:
        raise HTTPException(404, "not found")
    if user["rol"] == "ESTUDIANTE" and (not user.get("estudiante_id") or a["estudiante_id"] != user["estudiante_id"]):
        raise HTTPException(403, {"code": "assignment_forbidden", "message": "No tiene permiso para consultar esta asignación."})
    if user["rol"] == "ASESOR" and (not user.get("asesor_id") or user["asesor_id"] not in (a["asesor_academico_id"], a["asesor_empresa_id"])):
        raise HTTPException(403, {"code": "assignment_forbidden", "message": "No tiene permiso para consultar esta asignación."})
    if user["rol"] not in ("COORDINACION", "ESTUDIANTE", "ASESOR"):
        raise HTTPException(403, {"code": "assignment_forbidden", "message": "No tiene permiso para consultar esta asignación."})
    return a


@router.post("")
def create_assignment(body: AssignmentCreate, user=Depends(get_current_user)):
    if user["rol"] != "COORDINACION":
        raise HTTPException(403, {"code": "assignment_forbidden", "message": "Solo Coordinación puede crear asignaciones."})
    try:
        aid = create_asignacion(body.estudiante_id, body.proyecto_id, body.asesor_academico_id, body.asesor_empresa_id)
    except Exception as exc:
        sqlstate = getattr(exc, "sqlstate", None) or ""
        if sqlstate in ("RR001", "RR002", "RR003"):
            raise HTTPException(409, {"code": sqlstate.lower(), "message": "La asignación no puede guardarse con el estado actual de proyecto, cupo o asignaciones."}) from exc
        if sqlstate == "RR004":
            raise HTTPException(422, {"code": "invalid_assignment_reference", "message": "La asignación contiene referencias inválidas."}) from exc
        if sqlstate.startswith("23"):
            raise HTTPException(409, {"code": "assignment_conflict", "message": "La asignación entra en conflicto con los datos actuales."}) from exc
        if sqlstate.startswith("08") or type(exc).__name__ == "OperationalError":
            raise HTTPException(503, {"code": "database_unavailable", "message": "La base de datos no está disponible."}) from exc
        raise HTTPException(500, {"code": "assignment_write_failed", "message": "No se pudo guardar la asignación."}) from exc
    return {"id": aid, "operation_status": "partial", "projection_status": "pending"}


@router.patch("/{aid}/state")
def patch_state(aid: str, body: AssignmentStatePatch, user=Depends(require_roles("COORDINACION"))):
    try:
        a = update_asignacion_estado(aid, body.estado)
    except Exception as exc:
        raise HTTPException(500, {"code": "assignment_write_failed", "message": "No se pudo guardar la asignación."}) from exc
    if a is None:
        raise HTTPException(404, "not found")
    return {**a, "operation_status": "partial", "projection_status": "pending"}


@router.delete("/{aid}")
def delete_assignment(aid: str, user=Depends(require_roles("COORDINACION"))):
    try:
        if not delete_asignacion(aid):
            raise HTTPException(404, "not found")
        return {"ok": True, "operation_status": "partial", "projection_status": "pending"}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(500, {"code": "assignment_write_failed", "message": "No se pudo guardar la asignación."}) from exc

