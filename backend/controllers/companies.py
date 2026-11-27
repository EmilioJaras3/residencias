from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from backend.deps import get_current_user, require_roles
from backend.models import CompanyIn
from backend.repositories.relational import list_empresas, get_empresa, create_empresa, update_empresa, delete_empresa

router = APIRouter(prefix="/api/companies", tags=["companies"])


@router.get("")
def list_companies(user=Depends(get_current_user)):
    return list_empresas()


@router.get("/{eid}")
def get_company(eid: str, user=Depends(get_current_user)):
    c = get_empresa(eid)
    if c is None:
        raise HTTPException(404, "not found")
    return c


@router.post("")
def create_company(body: CompanyIn, user=Depends(require_roles("COORDINACION"))):
    try:
        return create_empresa(body.nombre, body.activa)
    except Exception as exc:
        raise HTTPException(400, str(exc))


@router.patch("/{eid}")
def patch_company(eid: str, body: dict, user=Depends(require_roles("COORDINACION"))):
    return update_empresa(eid, **body)


@router.delete("/{eid}")
def delete_company(eid: str, user=Depends(require_roles("COORDINACION"))):
    delete_empresa(eid)
    return {"ok": True}

