from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from backend.deps import get_current_user, require_roles
from backend.models import ReportIn
from backend.repositories.document import get_expediente, create_expediente, add_reporte, remove_reporte, update_respuesta
from backend.repositories.relational import get_asignacion

router = APIRouter(prefix="/api/expedientes", tags=["expedientes"])


@router.get("/{aid}")
def get_expediente_route(aid: str, user=Depends(get_current_user)):
    a = get_asignacion(aid)
    if a is None:
        raise HTTPException(404, "not found")
    if user["rol"] == "ESTUDIANTE" and a["estudiante_id"] != user["estudiante_id"]:
        raise HTTPException(403, "forbidden")
    doc = get_expediente(aid)
    if doc is None:
        doc = create_expediente(aid)
    return doc


@router.post("/{aid}/reportes")
def add_reporte_route(aid: str, body: ReportIn, user=Depends(get_current_user)):
    a = get_asignacion(aid)
    if a is None:
        raise HTTPException(404, "not found")
    if user["rol"] == "ESTUDIANTE" and a["estudiante_id"] != user["estudiante_id"]:
        raise HTTPException(403, "forbidden")
    doc = add_reporte(aid, body.model_dump())
    return doc


@router.delete("/{aid}/reportes/{id_reporte}")
def remove_reporte_route(aid: str, id_reporte: str, user=Depends(require_roles("COORDINACION", "ASESOR"))):
    return remove_reporte(aid, id_reporte) or {"ok": True}


@router.patch("/{aid}/respuestas")
def patch_respuesta(aid: str, body: dict, user=Depends(get_current_user)):
    doc = update_respuesta(aid, body["id_reporte"], body["id_evaluacion"], body["codigo_criterio"], body["valor"])
    return doc or {"ok": True}

