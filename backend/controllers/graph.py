from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from backend.deps import get_current_user
from backend.services import graph as graph_service

router = APIRouter(prefix="/api/graph", tags=["graph"])


@router.get("/recommendations/{student_id}")
def recommendations(student_id: str, user=Depends(get_current_user)):
    if user.get("rol") != "ESTUDIANTE" or not user.get("estudiante_id") or user["estudiante_id"] != student_id:
        raise HTTPException(403, "forbidden")
    try:
        return graph_service.recommendations(student_id)
    except graph_service.GraphNotFound as exc:
        raise HTTPException(404, str(exc)) from exc
    except graph_service.GraphServiceError as exc:
        raise HTTPException(503, str(exc)) from exc
    except Exception as exc:
        raise HTTPException(503, "recommendation data unavailable") from exc


@router.get("/contact-route")
def contact_route(student_id: str, company_id: str, user=Depends(get_current_user)):
    if user.get("rol") != "ESTUDIANTE" or not user.get("estudiante_id") or user["estudiante_id"] != student_id:
        raise HTTPException(403, "forbidden")
    try:
        return graph_service.contact_route(student_id, company_id)
    except graph_service.GraphNotFound as exc:
        raise HTTPException(404, str(exc)) from exc
    except graph_service.GraphServiceError as exc:
        raise HTTPException(503, str(exc)) from exc
    except Exception as exc:
        raise HTTPException(503, "contact graph unavailable") from exc
