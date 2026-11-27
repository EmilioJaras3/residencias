from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from backend.deps import get_current_user
from backend.repositories import graph as G
from backend.repositories.relational import get_proyecto

router = APIRouter(prefix="/api/graph", tags=["graph"])


@router.get("/recommendations/{student_id}")
def recommendations(student_id: str, user=Depends(get_current_user)):
    if user["rol"] == "ESTUDIANTE" and user["estudiante_id"] != student_id:
        raise HTTPException(403, "forbidden")
    recs = G.recommend_projects(student_id)
    enriched = []
    for r in recs:
        proj = get_proyecto(r["proyecto_id"])
        if proj is None or proj["estado"] != "ABIERTO":
            continue
        enriched.append({**r, "proyecto": proj})
    return enriched


@router.get("/contact-route")
def contact_route(student_id: str, company_id: str, user=Depends(get_current_user)):
    return G.contact_route(student_id, company_id)

