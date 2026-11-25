from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from backend.app.deps import get_current_user
from backend.app.repos import graph as G

router = APIRouter(prefix="/api/graph", tags=["graph"])


@router.get("/recommendations/{student_id}")
def recommendations(student_id: str, user=Depends(get_current_user)):
    if user["rol"] == "ESTUDIANTE" and user["estudiante_id"] != student_id:
        raise HTTPException(403, "forbidden")
    recs = G.recommend_projects(student_id)
    # enrich with project details and filter closed/active via PG
    from backend.app.repos import relational as R

    enriched = []
    for r in recs:
        proj = R.get_proyecto(r["proyecto_id"])
        if proj is None:
            continue
        if proj["estado"] != "ABIERTO":
            continue
        enriched.append({**r, "proyecto": proj})
    return enriched


@router.get("/contact-route")
def contact_route(student_id: str, company_id: str, user=Depends(get_current_user)):
    return G.contact_route(student_id, company_id)
