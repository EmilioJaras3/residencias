from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from backend.deps import get_current_user
from backend.models import ReportIn, ResponseUpdateIn
from backend.repositories.document import get_expediente, add_reporte, remove_reporte, update_respuesta
from backend.repositories.relational import get_asignacion, get_asesor, get_proyecto

router = APIRouter(prefix="/api/expedientes", tags=["expedientes"])


def _can_access_assignment(user: dict, assignment: dict, *, write: bool = False) -> bool:
    role = user.get("rol")
    if role == "ESTUDIANTE":
        return not write and bool(user.get("estudiante_id")) and assignment.get("estudiante_id") == user["estudiante_id"]
    if role == "ASESOR":
        advisor_id = user.get("asesor_id")
        return bool(advisor_id) and advisor_id in {
            assignment.get("asesor_academico_id"), assignment.get("asesor_empresa_id")
        }
    return False


def _authorized_assignment(aid: str, user: dict, *, write: bool = False) -> dict:
    try:
        assignment = get_asignacion(aid)
    except Exception:
        raise HTTPException(503, "assignment data unavailable")
    if assignment is None:
        raise HTTPException(404, "not found")
    if not _can_access_assignment(user, assignment, write=write):
        raise HTTPException(403, "forbidden")
    if user.get("rol") == "ASESOR":
        advisor_id = user["asesor_id"]
        try:
            advisor = get_asesor(advisor_id)
            project = get_proyecto(assignment["proyecto_id"])
        except Exception:
            raise HTTPException(503, "assignment authorization unavailable")
        if not advisor or not project:
            raise HTTPException(403, "forbidden")
        if advisor_id == assignment.get("asesor_academico_id"):
            authorized = advisor.get("tipo_asesor") == "ACADEMICO"
        else:
            authorized = (
                advisor_id == assignment.get("asesor_empresa_id")
                and advisor.get("tipo_asesor") == "EMPRESARIAL"
                and advisor.get("empresa_id") == project.get("empresa_id")
            )
        if not authorized:
            raise HTTPException(403, "forbidden")
    return assignment


@router.get("/{aid}")
def get_expediente_route(aid: str, user=Depends(get_current_user)):
    _authorized_assignment(aid, user)
    try:
        doc = get_expediente(aid)
    except Exception:
        raise HTTPException(503, "expediente data unavailable")
    if doc is None:
        raise HTTPException(404, "expediente pending projection")
    return doc


@router.post("/{aid}/reportes")
def add_reporte_route(aid: str, body: ReportIn, user=Depends(get_current_user)):
    _authorized_assignment(aid, user, write=True)
    try:
        doc = add_reporte(aid, body.model_dump())
        if doc is None and get_expediente(aid) is None:
            raise HTTPException(404, "expediente pending projection")
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(503, "expediente data unavailable")
    if doc is None:
        raise HTTPException(409, "report period or id already exists")
    return doc


@router.delete("/{aid}/reportes/{id_reporte}")
def remove_reporte_route(aid: str, id_reporte: str, user=Depends(get_current_user)):
    _authorized_assignment(aid, user, write=True)
    try:
        return remove_reporte(aid, id_reporte) or {"ok": True}
    except Exception:
        raise HTTPException(503, "expediente data unavailable")


@router.patch("/{aid}/respuestas")
def patch_respuesta(aid: str, body: ResponseUpdateIn, user=Depends(get_current_user)):
    _authorized_assignment(aid, user, write=True)
    try:
        doc = update_respuesta(aid, body.id_reporte, body.id_evaluacion, body.codigo_criterio, body.valor)
    except Exception:
        raise HTTPException(503, "expediente data unavailable")
    return doc or {"ok": True}

