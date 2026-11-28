from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from backend.deps import get_current_user
from backend.services.profile import build_profile

router = APIRouter(prefix="/api/profile", tags=["profile"])


@router.get("/me")
def get_my_profile(user: dict = Depends(get_current_user)):
    student_id = user.get("estudiante_id")
    if user.get("rol") != "ESTUDIANTE" or not student_id:
        raise HTTPException(status_code=403, detail="student profile forbidden")
    return build_profile(student_id)
