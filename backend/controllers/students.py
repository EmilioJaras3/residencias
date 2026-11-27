from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from backend.deps import get_current_user, require_roles
from backend.models import StudentIn, StudentPatch
from backend.repositories.relational import list_estudiantes, get_estudiante, create_estudiante, update_estudiante, delete_estudiante

router = APIRouter(prefix="/api/students", tags=["students"])


@router.get("")
def list_students(carrera_id: str | None = None, estado: str | None = None, limit: int | None = None, offset: int = 0, user=Depends(get_current_user)):
    return list_estudiantes(carrera_id, estado, limit, offset)


@router.get("/{sid}")
def get_student(sid: str, user=Depends(get_current_user)):
    s = get_estudiante(sid)
    if s is None:
        raise HTTPException(404, "not found")
    if user["rol"] == "ESTUDIANTE" and user["estudiante_id"] != sid:
        raise HTTPException(403, "forbidden")
    return s


@router.post("")
def create_student(body: StudentIn, user=Depends(require_roles("COORDINACION"))):
    try:
        return create_estudiante(body.matricula, body.nombre, body.carrera_id, body.estado)
    except Exception as exc:
        raise HTTPException(400, str(exc))


@router.patch("/{sid}")
def patch_student(sid: str, body: StudentPatch, user=Depends(require_roles("COORDINACION"))):
    return update_estudiante(sid, **body.model_dump(exclude_none=True))


@router.delete("/{sid}")
def delete_student(sid: str, user=Depends(require_roles("COORDINACION"))):
    delete_estudiante(sid)
    return {"ok": True}

