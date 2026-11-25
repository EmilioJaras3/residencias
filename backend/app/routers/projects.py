from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from backend.app.deps import get_current_user, require_roles
from backend.app.models import ProjectIn, ProjectPatch
from backend.app.repos import relational as R
from backend.app.services import outbox as O

router = APIRouter(prefix="/api/projects", tags=["projects"])


@router.get("")
def list_projects(empresa_id: str | None = None, estado: str | None = None, limit: int | None = None, offset: int = 0, user=Depends(get_current_user)):
    return R.list_proyectos(empresa_id, estado, limit, offset)


@router.get("/{pid}")
def get_project(pid: str, user=Depends(get_current_user)):
    p = R.get_proyecto(pid)
    if p is None:
        raise HTTPException(404, "not found")
    return p


@router.get("/{pid}/cupo")
def cupo(pid: str, user=Depends(get_current_user)):
    return R.cupo_disponible(pid)


@router.post("")
def create_project(body: ProjectIn, user=Depends(require_roles("COORDINACION"))):
    try:
        proj = R.create_proyecto(body.nombre, body.modalidad, body.cupo, body.empresa_id, body.estado)
        R.create_outbox_event("proyecto.creado", "proyecto_residencia", proj["id"], {"empresa_id": body.empresa_id})
        return proj
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(400, str(exc))


@router.patch("/{pid}")
def patch_project(pid: str, body: ProjectPatch, user=Depends(require_roles("COORDINACION"))):
    proj = R.update_proyecto(pid, **body.model_dump(exclude_none=True))
    R.create_outbox_event("proyecto.actualizado", "proyecto_residencia", pid, body.model_dump(exclude_none=True))
    return proj


@router.delete("/{pid}")
def delete_project(pid: str, user=Depends(require_roles("COORDINACION"))):
    R.delete_proyecto(pid)
    R.create_outbox_event("proyecto.eliminado", "proyecto_residencia", pid, {})
    return {"ok": True}
