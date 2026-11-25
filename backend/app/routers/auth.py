from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status

from backend.app.config import COOKIE_SECURE
from backend.app.deps import csrf_protect, get_current_user
from backend.app.models import LoginRequest, LoginResponse, UserOut
from backend.app.services.auth import login, logout

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse)
def do_login(body: LoginRequest, response: Response):
    result = login(body.username, body.password)
    if result is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="credenciales inválidas")
    token, csrf, user = result
    response.set_cookie("rr_session", token, httponly=True, samesite="lax", secure=COOKIE_SECURE, max_age=8 * 3600)
    response.set_cookie("rr_csrf", csrf, httponly=False, samesite="lax", secure=COOKIE_SECURE, max_age=8 * 3600)
    return LoginResponse(user=UserOut(**user), csrf_token=csrf)


@router.post("/logout", dependencies=[Depends(csrf_protect)])
def do_logout(request: Request, response: Response):
    token = request.cookies.get("rr_session")
    if token:
        logout(token)
    response.delete_cookie("rr_session")
    response.delete_cookie("rr_csrf")
    return {"ok": True}


@router.get("/me", response_model=UserOut)
def me(user: dict = Depends(get_current_user)):
    return UserOut(
        id=user["cuenta_id"],
        username=user["username"],
        rol=user["rol"],
        estudiante_id=user["estudiante_id"],
        asesor_id=user["asesor_id"],
    )
