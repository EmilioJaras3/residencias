from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from backend.app.deps import get_current_user, require_roles
from backend.app.models import CompanyIn
from backend.app.repos import relational as R

router = APIRouter(prefix="/api/companies", tags=["companies"])


@router.get("")
def list_companies(user=Depends(get_current_user)):
    return R.list_empresas()


@router.get("/{eid}")
def get_company(eid: str, user=Depends(get_current_user)):
    c = R.get_empresa(eid)
    if c is None:
        raise HTTPException(404, "not found")
    return c


@router.post("")
def create_company(body: CompanyIn, user=Depends(require_roles("COORDINACION"))):
    try:
        return R.create_empresa(body.nombre, body.activa)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(400, str(exc))


@router.patch("/{eid}")
def patch_company(eid: str, body: dict, user=Depends(require_roles("COORDINACION"))):
    return R.update_empresa(eid, **body)


@router.delete("/{eid}")
def delete_company(eid: str, user=Depends(require_roles("COORDINACION"))):
    R.delete_empresa(eid)
    return {"ok": True}
