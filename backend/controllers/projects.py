from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from backend.deps import get_current_user, require_roles
from backend.models import ProjectIn, ProjectPatch
from backend.repositories.relational import list_proyectos, get_proyecto, create_proyecto, update_proyecto, delete_proyecto, cupo_disponible

router = APIRouter(prefix="/api/projects", tags=["projects"])


def _database_error(exc: Exception) -> HTTPException:
    sqlstate = getattr(exc, "sqlstate", None) or ""
    if sqlstate.startswith("23"):
        return HTTPException(409, {"code": "project_conflict", "message": "La operación entra en conflicto con datos existentes."})
    if sqlstate.startswith("08") or type(exc).__name__ == "OperationalError":
        return HTTPException(503, {"code": "database_unavailable", "message": "La base de datos no está disponible."})
    return HTTPException(500, {"code": "project_write_failed", "message": "No se pudo guardar el proyecto."})


def _projection_pending(result: dict) -> dict:
    return {**result, "operation_status": "partial", "projection_status": "pending"}


@router.get("")
def list_projects(empresa_id: str | None = None, estado: str | None = None, limit: int | None = None, offset: int = 0, user=Depends(get_current_user)):
    return list_proyectos(empresa_id, estado, limit, offset)


@router.get("/{pid}")
def get_project(pid: str, user=Depends(get_current_user)):
    p = get_proyecto(pid)
    if p is None:
        raise HTTPException(404, "not found")
    return p


@router.get("/{pid}/cupo")
def cupo(pid: str, user=Depends(get_current_user)):
    return cupo_disponible(pid)


@router.post("")
def create_project(body: ProjectIn, user=Depends(require_roles("COORDINACION"))):
    try:
        proj = create_proyecto(body.nombre, body.modalidad, body.cupo, body.empresa_id, body.estado)
        return _projection_pending(proj)
    except Exception as exc:
        raise _database_error(exc) from exc


@router.patch("/{pid}")
def patch_project(pid: str, body: ProjectPatch, user=Depends(require_roles("COORDINACION"))):
    try:
        fields = body.model_dump(exclude_none=True)
        proj = update_proyecto(pid, **fields)
        if proj is None:
            raise HTTPException(404, {"code": "project_not_found", "message": "No se encontró el proyecto."})
        if not fields:
            return {**proj, "operation_status": "committed", "projection_status": "not_required"}
        return _projection_pending(proj)
    except HTTPException:
        raise
    except Exception as exc:
        raise _database_error(exc) from exc


@router.delete("/{pid}")
def delete_project(pid: str, user=Depends(require_roles("COORDINACION"))):
    try:
        if not delete_proyecto(pid):
            raise HTTPException(404, {"code": "project_not_found", "message": "No se encontró el proyecto."})
        return _projection_pending({"ok": True})
    except HTTPException:
        raise
    except Exception as exc:
        raise _database_error(exc) from exc

