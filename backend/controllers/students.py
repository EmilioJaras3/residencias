from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from backend.deps import get_current_user, require_roles
from backend.models import StudentIn, StudentPatch
from backend.repositories.relational import list_estudiantes, get_estudiante, create_estudiante, update_estudiante, delete_estudiante

router = APIRouter(prefix="/api/students", tags=["students"])


def _student_read_identity(user: dict) -> tuple[str, str | None, str | None]:
    role = user.get("rol")
    student_id = user.get("estudiante_id")
    advisor_id = user.get("asesor_id")
    if role == "ESTUDIANTE" and student_id:
        return role, student_id, None
    if role == "ASESOR" and advisor_id:
        return role, None, advisor_id
    if role == "COORDINACION":
        return role, None, None
    raise HTTPException(403, "forbidden")


@router.get("")
def list_students(carrera_id: str | None = None, estado: str | None = None, limit: int | None = None, offset: int = 0, user=Depends(get_current_user)):
    role, student_id, advisor_id = _student_read_identity(user)
    return list_estudiantes(
        carrera_id, estado, limit, offset,
        rol=role, estudiante_id=student_id, asesor_id=advisor_id,
    )


@router.get("/{sid}")
def get_student(sid: str, user=Depends(get_current_user)):
    role, student_id, advisor_id = _student_read_identity(user)
    s = get_estudiante(sid, rol=role, estudiante_id=student_id, asesor_id=advisor_id)
    if s is None:
        raise HTTPException(404, "not found")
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

