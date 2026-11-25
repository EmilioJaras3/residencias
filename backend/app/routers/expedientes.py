from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from backend.app.deps import get_current_user, require_roles
from backend.app.models import ReportIn
from backend.app.repos import document as D
from backend.app.repos import relational as R

router = APIRouter(prefix="/api/expedientes", tags=["expedientes"])


@router.get("/{aid}")
def get_expediente(aid: str, user=Depends(get_current_user)):
    a = R.get_asignacion(aid)
    if a is None:
        raise HTTPException(404, "not found")
    if user["rol"] == "ESTUDIANTE" and a["estudiante_id"] != user["estudiante_id"]:
        raise HTTPException(403, "forbidden")
    doc = D.get_expediente(aid)
    if doc is None:
        doc = D.create_expediente(aid)
    return doc


@router.post("/{aid}/reportes")
def add_reporte(aid: str, body: ReportIn, user=Depends(get_current_user)):
    a = R.get_asignacion(aid)
    if a is None:
        raise HTTPException(404, "not found")
    if user["rol"] == "ESTUDIANTE" and a["estudiante_id"] != user["estudiante_id"]:
        raise HTTPException(403, "forbidden")
    doc = D.add_reporte(aid, body.model_dump())
    return doc


@router.delete("/{aid}/reportes/{id_reporte}")
def remove_reporte(aid: str, id_reporte: str, user=Depends(require_roles("COORDINACION", "ASESOR"))):
    return D.remove_reporte(aid, id_reporte) or {"ok": True}


@router.patch("/{aid}/respuestas")
def patch_respuesta(aid: str, body: dict, user=Depends(get_current_user)):
    # body: {id_reporte, id_evaluacion, codigo_criterio, valor}
    doc = D.update_respuesta(
        aid, body["id_reporte"], body["id_evaluacion"], body["codigo_criterio"], body["valor"]
    )
    return doc or {"ok": True}
