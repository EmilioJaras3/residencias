from __future__ import annotations

from fastapi import Depends, HTTPException, Request, status

from backend.config import CORS_ORIGINS
from backend.repositories.relational import get_session_by_token
from backend.services.auth import current_user


def get_session_token(request: Request) -> str | None:
    return request.cookies.get("rr_session")


def get_current_user(request: Request) -> dict:
    token = request.cookies.get("rr_session")
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="no session")
    user = current_user(token)
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid session")
    csrf_protect(request)
    return user


def require_roles(*roles: str):
    def dep(user: dict = Depends(get_current_user)) -> dict:
        if user["rol"] not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="forbidden")
        return user

    return dep


def csrf_protect(request: Request) -> None:
    origin = request.headers.get("origin")
    if origin is not None and origin not in CORS_ORIGINS:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="origin not allowed")
    if request.method in ("GET", "HEAD", "OPTIONS"):
        return
    cookie = request.cookies.get("rr_csrf")
    header = request.headers.get("x-csrf-token")
    if not cookie or not header or cookie != header:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="csrf mismatch")

