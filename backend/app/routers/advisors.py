from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from backend.app.deps import get_current_user, require_roles
from backend.app.models import AdvisorIn
from backend.app.repos import relational as R

router = APIRouter(prefix="/api/advisors", tags=["advisors"])


@router.get("")
def list_advisors(user=Depends(get_current_user)):
    return R.list_asesores()


@router.get("/{aid}")
def get_advisor(aid: str, user=Depends(get_current_user)):
    a = R.get_asesor(aid)
    if a is None:
        raise HTTPException(404, "not found")
    return a


@router.post("")
def create_advisor(body: AdvisorIn, user=Depends(require_roles("COORDINACION"))):
    try:
        return R.create_asesor(body.nombre, body.tipo_asesor, body.empresa_id)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(400, str(exc))


@router.patch("/{aid}")
def patch_advisor(aid: str, body: dict, user=Depends(require_roles("COORDINACION"))):
    return R.update_asesor(aid, **body)


@router.delete("/{aid}")
def delete_advisor(aid: str, user=Depends(require_roles("COORDINACION"))):
    R.delete_asesor(aid)
    return {"ok": True}
