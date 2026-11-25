from __future__ import annotations

import secrets
from datetime import datetime

from backend.app.db import pg_conn
from backend.app.repos.relational import (
    get_cuenta_by_login,
    create_session,
    revoke_session,
    get_session_by_token,
)
from backend.app.security import (
    hash_password,
    verify_password,
    new_session_token,
    digest_token,
    session_expiry,
    new_csrf_token,
)


def authenticate(username: str, password: str) -> dict | None:
    cuenta = get_cuenta_by_login(username)
    if not cuenta or not cuenta["activa"]:
        return None
    if not verify_password(password, cuenta["password_hash"]):
        return None
    return cuenta


def login(username: str, password: str) -> tuple[str, str, dict] | None:
    cuenta = authenticate(username, password)
    if cuenta is None:
        return None
    token = new_session_token()
    digest = digest_token(token)
    create_session(cuenta["id"], digest, session_expiry())
    csrf = new_csrf_token()
    user = {
        "id": str(cuenta["id"]),
        "username": cuenta["identificador_login"],
        "rol": cuenta["rol"],
        "estudiante_id": str(cuenta["estudiante_id"]) if cuenta["estudiante_id"] else None,
        "asesor_id": str(cuenta["asesor_id"]) if cuenta["asesor_id"] else None,
    }
    return token, csrf, user


def logout(token: str) -> None:
    revoke_session(token)


def current_user(token: str) -> dict | None:
    session = get_session_by_token(token)
    if session is None:
        return None
    return {
        "session_id": str(session["id"]),
        "cuenta_id": str(session["cuenta_id"]),
        "rol": session["rol"],
        "estudiante_id": str(session["estudiante_id"]) if session["estudiante_id"] else None,
        "asesor_id": str(session["asesor_id"]) if session["asesor_id"] else None,
        "username": session["identificador_login"],
    }
