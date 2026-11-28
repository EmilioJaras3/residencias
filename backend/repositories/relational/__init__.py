from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone

import psycopg

from backend.db import pg_conn


def _row_to_dict(cur, row):
    cols = [d[0] for d in cur.description]
    return dict(zip(cols, row))


def fetch_all(query: str, params=()) -> list[dict]:
    conn = pg_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(query, params)
            rows = cur.fetchall()
            cols = [d[0] for d in cur.description]
        result = []
        for r in rows:
            d = {}
            for col, val in zip(cols, r):
                if isinstance(val, uuid.UUID):
                    val = str(val)
                d[col] = val
            result.append(d)
        return result
    except Exception:
        try:
            conn.rollback()
        except Exception:  # noqa: BLE001
            pass
        raise


def fetch_one(query: str, params=()) -> dict | None:
    rows = fetch_all(query, params)
    return rows[0] if rows else None


# ---- identidad helper ----
def new_uuid() -> str:
    return str(uuid.uuid4())


def insert_identity(entity_id: str, tipo: str) -> None:
    conn = pg_conn()
    with conn.cursor() as cur:
        cur.execute("INSERT INTO identidad (id, tipo) VALUES (%s, %s)", (entity_id, tipo))
    conn.commit()


# ---- carreras ----
def list_carreras() -> list[dict]:
    return fetch_all("SELECT id, codigo, nombre, activa FROM carrera ORDER BY nombre")


def get_carrera(cid: str) -> dict | None:
    return fetch_one("SELECT id, codigo, nombre, activa FROM carrera WHERE id=%s", (cid,))


def create_carrera(codigo: str, nombre: str, activa: bool = True) -> dict:
    cid = new_uuid()
    conn = pg_conn()
    with conn.cursor() as cur:
        cur.execute("INSERT INTO identidad (id, tipo) VALUES (%s, 'CARRERA')", (cid,))
        cur.execute(
            "INSERT INTO carrera (id, codigo, nombre, activa) VALUES (%s, %s, %s, %s)",
            (cid, codigo, nombre, activa),
        )
    conn.commit()
    return {"id": cid, "codigo": codigo, "nombre": nombre, "activa": activa}


def update_carrera(cid: str, **fields) -> dict | None:
    allowed = {"codigo", "nombre", "activa"}
    sets = []
    vals = []
    for k, v in fields.items():
        if k in allowed and v is not None:
            sets.append(f"{k} = %s")
            vals.append(v)
    if not sets:
        return get_carrera(cid)
    vals.append(cid)
    conn = pg_conn()
    with conn.cursor() as cur:
        cur.execute(f"UPDATE carrera SET {', '.join(sets)} WHERE id=%s", vals)
    conn.commit()
    return get_carrera(cid)


def delete_carrera(cid: str) -> bool:
    conn = pg_conn()
    with conn.cursor() as cur:
        cur.execute("DELETE FROM carrera WHERE id=%s", (cid,))
        cur.execute("DELETE FROM identidad WHERE id=%s AND tipo='CARRERA'", (cid,))
    conn.commit()
    return True


# ---- empresas ----
def list_empresas() -> list[dict]:
    return fetch_all("SELECT id, nombre, activa FROM empresa ORDER BY nombre")


def get_empresa(eid: str) -> dict | None:
    return fetch_one("SELECT id, nombre, activa FROM empresa WHERE id=%s", (eid,))


def create_empresa(nombre: str, activa: bool = True) -> dict:
    eid = new_uuid()
    conn = pg_conn()
    with conn.cursor() as cur:
        cur.execute("INSERT INTO identidad (id, tipo) VALUES (%s, 'EMPRESA')", (eid,))
        cur.execute("INSERT INTO empresa (id, nombre, activa) VALUES (%s, %s, %s)", (eid, nombre, activa))
    conn.commit()
    return {"id": eid, "nombre": nombre, "activa": activa}


def update_empresa(eid: str, **fields) -> dict | None:
    allowed = {"nombre", "activa"}
    sets, vals = [], []
    for k, v in fields.items():
        if k in allowed and v is not None:
            sets.append(f"{k} = %s")
            vals.append(v)
    if not sets:
        return get_empresa(eid)
    vals.append(eid)
    conn = pg_conn()
    with conn.cursor() as cur:
        cur.execute(f"UPDATE empresa SET {', '.join(sets)} WHERE id=%s", vals)
    conn.commit()
    return get_empresa(eid)


def delete_empresa(eid: str) -> bool:
    conn = pg_conn()
    with conn.cursor() as cur:
        cur.execute("DELETE FROM empresa WHERE id=%s", (eid,))
        cur.execute("DELETE FROM identidad WHERE id=%s AND tipo='EMPRESA'", (eid,))
    conn.commit()
    return True


# ---- asesores ----
def list_asesores() -> list[dict]:
    return fetch_all(
        "SELECT id, nombre, tipo_asesor, empresa_id FROM asesor ORDER BY nombre"
    )


def get_asesor(aid: str) -> dict | None:
    return fetch_one("SELECT id, nombre, tipo_asesor, empresa_id FROM asesor WHERE id=%s", (aid,))


def create_asesor(nombre: str, tipo_asesor: str, empresa_id: str | None) -> dict:
    aid = new_uuid()
    conn = pg_conn()
    with conn.cursor() as cur:
        cur.execute("INSERT INTO identidad (id, tipo) VALUES (%s, 'ASESOR')", (aid,))
        cur.execute(
            "INSERT INTO asesor (id, nombre, tipo_asesor, empresa_id) VALUES (%s, %s, %s, %s)",
            (aid, nombre, tipo_asesor, empresa_id),
        )
    conn.commit()
    return {"id": aid, "nombre": nombre, "tipo_asesor": tipo_asesor, "empresa_id": empresa_id}


def update_asesor(aid: str, **fields) -> dict | None:
    allowed = {"nombre", "tipo_asesor", "empresa_id"}
    sets, vals = [], []
    for k, v in fields.items():
        if k in allowed:
            sets.append(f"{k} = %s")
            vals.append(v)
    if not sets:
        return get_asesor(aid)
    vals.append(aid)
    conn = pg_conn()
    with conn.cursor() as cur:
        cur.execute(f"UPDATE asesor SET {', '.join(sets)} WHERE id=%s", vals)
    conn.commit()
    return get_asesor(aid)


def delete_asesor(aid: str) -> bool:
    conn = pg_conn()
    with conn.cursor() as cur:
        cur.execute("DELETE FROM asesor WHERE id=%s", (aid,))
        cur.execute("DELETE FROM identidad WHERE id=%s AND tipo='ASESOR'", (aid,))
    conn.commit()
    return True


# ---- estudiantes ----
def _student_access_scope(
    rol: str | None, estudiante_id: str | None, asesor_id: str | None
) -> tuple[str, list] | None:
    """Return a parameterized student visibility predicate; None preserves legacy unscoped calls."""
    if rol is None or rol == "COORDINACION":
        return None
    if rol == "ESTUDIANTE" and estudiante_id:
        return "id=%s", [estudiante_id]
    if rol == "ASESOR" and asesor_id:
        return (
            "EXISTS (SELECT 1 FROM asignacion a WHERE a.estudiante_id=estudiante.id "
            "AND a.estado='ACTIVA' AND (a.asesor_academico_id=%s OR a.asesor_empresa_id=%s))",
            [asesor_id, asesor_id],
        )
    return "FALSE", []


def list_estudiantes(
    carrera_id: str | None = None,
    estado: str | None = None,
    limit: int | None = None,
    offset: int = 0,
    *,
    rol: str | None = None,
    estudiante_id: str | None = None,
    asesor_id: str | None = None,
) -> list[dict]:
    q = "SELECT id, matricula, nombre, carrera_id, estado FROM estudiante WHERE TRUE"
    params: list = []
    scope = _student_access_scope(rol, estudiante_id, asesor_id)
    if scope:
        predicate, scope_params = scope
        q += f" AND {predicate}"
        params.extend(scope_params)
    if carrera_id:
        q += " AND carrera_id=%s"
        params.append(carrera_id)
    if estado:
        q += " AND estado=%s"
        params.append(estado)
    q += " ORDER BY matricula"
    if limit is not None:
        q += " LIMIT %s OFFSET %s"
        params.extend([limit, offset])
    return fetch_all(q, params)


def get_estudiante(
    sid: str,
    *,
    rol: str | None = None,
    estudiante_id: str | None = None,
    asesor_id: str | None = None,
) -> dict | None:
    q = "SELECT id, matricula, nombre, carrera_id, estado FROM estudiante WHERE id=%s"
    params: list = [sid]
    scope = _student_access_scope(rol, estudiante_id, asesor_id)
    if scope:
        predicate, scope_params = scope
        q += f" AND {predicate}"
        params.extend(scope_params)
    return fetch_one(q, tuple(params))


def create_estudiante(matricula: str, nombre: str, carrera_id: str, estado: str) -> dict:
    sid = new_uuid()
    conn = pg_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO identidad (id, tipo) VALUES (%s, 'ESTUDIANTE')", (sid,))
            cur.execute(
                "INSERT INTO estudiante (id, matricula, nombre, carrera_id, estado) VALUES (%s, %s, %s, %s, %s)",
                (sid, matricula, nombre, carrera_id, estado),
            )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    return {"id": sid, "matricula": matricula, "nombre": nombre, "carrera_id": carrera_id, "estado": estado}


def update_estudiante(sid: str, **fields) -> dict | None:
    allowed = {"nombre", "carrera_id", "estado"}
    sets, vals = [], []
    for k, v in fields.items():
        if k in allowed and v is not None:
            sets.append(f"{k} = %s")
            vals.append(v)
    if not sets:
        return get_estudiante(sid)
    vals.append(sid)
    conn = pg_conn()
    with conn.cursor() as cur:
        cur.execute(f"UPDATE estudiante SET {', '.join(sets)} WHERE id=%s", vals)
    conn.commit()
    return get_estudiante(sid)


def delete_estudiante(sid: str) -> bool:
    conn = pg_conn()
    with conn.cursor() as cur:
        cur.execute("DELETE FROM estudiante WHERE id=%s", (sid,))
        cur.execute("DELETE FROM identidad WHERE id=%s AND tipo='ESTUDIANTE'", (sid,))
    conn.commit()
    return True


# ---- proyectos ----
def list_proyectos(empresa_id: str | None = None, estado: str | None = None, limit: int | None = None, offset: int = 0) -> list[dict]:
    q = "SELECT id, nombre, modalidad, cupo, empresa_id, estado FROM proyecto_residencia WHERE TRUE"
    params: list = []
    if empresa_id:
        q += " AND empresa_id=%s"
        params.append(empresa_id)
    if estado:
        q += " AND estado=%s"
        params.append(estado)
    q += " ORDER BY nombre"
    if limit is not None:
        q += " LIMIT %s OFFSET %s"
        params.extend([limit, offset])
    return fetch_all(q, params)


def get_proyecto(pid: str) -> dict | None:
    return fetch_one("SELECT id, nombre, modalidad, cupo, empresa_id, estado FROM proyecto_residencia WHERE id=%s", (pid,))


def create_proyecto(nombre: str, modalidad: str, cupo: int, empresa_id: str, estado: str) -> dict:
    pid = new_uuid()
    conn = pg_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO identidad (id, tipo) VALUES (%s, 'PROYECTO_RESIDENCIA')", (pid,))
            cur.execute(
                "INSERT INTO proyecto_residencia (id, nombre, modalidad, cupo, empresa_id, estado) VALUES (%s, %s, %s, %s, %s, %s)",
                (pid, nombre, modalidad, cupo, empresa_id, estado),
            )
            _insert_outbox_event(cur, "proyecto.creado", "proyecto_residencia", pid, {"empresa_id": empresa_id})
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    return {"id": pid, "nombre": nombre, "modalidad": modalidad, "cupo": cupo, "empresa_id": empresa_id, "estado": estado}


def update_proyecto(pid: str, **fields) -> dict | None:
    allowed = {"nombre", "modalidad", "cupo", "empresa_id", "estado"}
    sets, vals = [], []
    for k, v in fields.items():
        if k in allowed and v is not None:
            sets.append(f"{k} = %s")
            vals.append(v)
    if not sets:
        return get_proyecto(pid)
    vals.append(pid)
    conn = pg_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(f"UPDATE proyecto_residencia SET {', '.join(sets)} WHERE id=%s", vals)
            if cur.rowcount:
                _insert_outbox_event(cur, "proyecto.actualizado", "proyecto_residencia", pid, fields)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    return get_proyecto(pid)


def delete_proyecto(pid: str) -> bool:
    conn = pg_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM proyecto_residencia WHERE id=%s", (pid,))
            deleted = bool(cur.rowcount)
            if deleted:
                cur.execute("DELETE FROM identidad WHERE id=%s AND tipo='PROYECTO_RESIDENCIA'", (pid,))
                _insert_outbox_event(cur, "proyecto.eliminado", "proyecto_residencia", pid, {})
        conn.commit()
        return deleted
    except Exception:
        conn.rollback()
        raise


def cupo_disponible(pid: str) -> dict:
    p = get_proyecto(pid)
    rows = fetch_all(
        "SELECT count(*) AS n FROM asignacion WHERE proyecto_id=%s AND estado='ACTIVA'", (pid,)
    )
    ocupacion = rows[0]["n"] if rows else 0
    return {"proyecto_id": pid, "cupo": p["cupo"], "ocupacion_activa": ocupacion, "disponible": p["cupo"] - ocupacion}


# ---- asignaciones ----
def list_asignaciones(estudiante_id: str | None = None, proyecto_id: str | None = None, estado: str | None = None, asesor_id: str | None = None) -> list[dict]:
    q = ("SELECT id, estudiante_id, proyecto_id, asesor_academico_id, asesor_empresa_id, estado, fecha_asignacion "
         "FROM asignacion WHERE TRUE")
    params: list = []
    if estudiante_id:
        q += " AND estudiante_id=%s"
        params.append(estudiante_id)
    if proyecto_id:
        q += " AND proyecto_id=%s"
        params.append(proyecto_id)
    if estado:
        q += " AND estado=%s"
        params.append(estado)
    if asesor_id:
        q += " AND (asesor_academico_id=%s OR asesor_empresa_id=%s)"
        params.extend((asesor_id, asesor_id))
    q += " ORDER BY fecha_asignacion DESC"
    return fetch_all(q, params)


def get_asignacion(aid: str) -> dict | None:
    return fetch_one(
        "SELECT id, estudiante_id, proyecto_id, asesor_academico_id, asesor_empresa_id, estado, fecha_asignacion "
        "FROM asignacion WHERE id=%s",
        (aid,),
    )


def create_asignacion(estudiante_id: str, proyecto_id: str, asesor_academico_id: str, asesor_empresa_id: str | None) -> str:
    conn = pg_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT fn_crear_asignacion(%s, %s, %s, %s)",
                (estudiante_id, proyecto_id, asesor_academico_id, asesor_empresa_id),
            )
            aid = str(cur.fetchone()[0])
            _insert_outbox_event(cur, "asignacion.creada", "asignacion", aid, {"estudiante_id": estudiante_id, "proyecto_id": proyecto_id})
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    return aid


def update_asignacion_estado(aid: str, estado: str) -> dict | None:
    conn = pg_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("UPDATE asignacion SET estado=%s WHERE id=%s", (estado, aid))
            if cur.rowcount:
                _insert_outbox_event(cur, "asignacion.actualizada", "asignacion", aid, {"estado": estado})
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    result = get_asignacion(aid)
    return result


def delete_asignacion(aid: str) -> bool:
    conn = pg_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM asignacion WHERE id=%s", (aid,))
            deleted = bool(cur.rowcount)
            if deleted:
                cur.execute("DELETE FROM identidad WHERE id=%s AND tipo='ASIGNACION'", (aid,))
                _insert_outbox_event(cur, "asignacion.eliminada", "asignacion", aid, {})
        conn.commit()
        return deleted
    except Exception:
        conn.rollback()
        raise


# ---- cuentas / sesiones ----
def get_cuenta_by_login(username: str) -> dict | None:
    return fetch_one(
        "SELECT id, identificador_login, password_hash, rol, estudiante_id, asesor_id, activa "
        "FROM cuenta_usuario WHERE identificador_login=%s",
        (username,),
    )


def create_cuenta(username: str, password_hash: str, rol: str, estudiante_id: str | None, asesor_id: str | None) -> dict:
    conn = pg_conn()
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO cuenta_usuario (identificador_login, password_hash, rol, estudiante_id, asesor_id) "
            "VALUES (%s, %s, %s, %s, %s) RETURNING id",
            (username, password_hash, rol, estudiante_id, asesor_id),
        )
        cid = str(cur.fetchone()[0])
    conn.commit()
    return {"id": cid, "identificador_login": username, "rol": rol}


def create_session(cuenta_id: str, token_digest: bytes, expira_en: datetime) -> str:
    conn = pg_conn()
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO sesion_usuario (cuenta_id, token_digest, expira_en) VALUES (%s, %s, %s) RETURNING id",
            (cuenta_id, token_digest, expira_en),
        )
        sid = str(cur.fetchone()[0])
    conn.commit()
    return sid


def get_session_by_token(token: str) -> dict | None:
    digest = digest_token_bytes(token)
    rows = fetch_all(
        "SELECT s.id, s.cuenta_id, s.expira_en, s.revocada_en, c.rol, c.estudiante_id, c.asesor_id, "
        "c.identificador_login, c.activa FROM sesion_usuario s JOIN cuenta_usuario c ON c.id=s.cuenta_id "
        "WHERE s.token_digest=%s",
        (digest,),
    )
    if not rows:
        return None
    r = rows[0]
    if r["revocada_en"] is not None:
        return None
    exp = r["expira_en"]
    if exp.tzinfo is None:
        exp = exp.replace(tzinfo=timezone.utc)
    if exp < datetime.now(timezone.utc):
        return None
    if not r["activa"]:
        return None
    return r


def revoke_session(token: str) -> None:
    digest = digest_token_bytes(token)
    conn = pg_conn()
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE sesion_usuario SET revocada_en=now() WHERE token_digest=%s AND revocada_en IS NULL",
            (digest,),
        )
    conn.commit()


def digest_token_bytes(token: str) -> bytes:
    import hashlib

    return hashlib.sha256(token.encode("utf-8")).digest()


# ---- outbox ----
def _insert_outbox_event(cur, event_type: str, aggregate_type: str, aggregate_id: str, payload: dict) -> str:
    eid = new_uuid()
    cur.execute(
        "INSERT INTO outbox_events (id, event_type, aggregate_type, aggregate_id, payload) VALUES (%s, %s, %s, %s, %s::jsonb)",
        (eid, event_type, aggregate_type, aggregate_id, json.dumps(payload)),
    )
    return eid


def create_outbox_event(event_type: str, aggregate_type: str, aggregate_id: str, payload: dict) -> str:
    conn = pg_conn()
    try:
        with conn.cursor() as cur:
            eid = _insert_outbox_event(cur, event_type, aggregate_type, aggregate_id, payload)
        conn.commit()
        return eid
    except Exception:
        conn.rollback()
        raise


def list_outbox(status: str | None = None, limit: int = 100) -> list[dict]:
    q = "SELECT id, event_type, aggregate_type, aggregate_id, status, attempts, last_error, available_at, created_at, processed_at FROM outbox_events"
    params: list = []
    if status:
        q += " WHERE status=%s"
        params.append(status)
    q += " ORDER BY created_at LIMIT %s"
    params.append(limit)
    rows = fetch_all(q, params)
    for r in rows:
        for k in ("available_at", "created_at", "processed_at"):
            if r.get(k) is not None:
                r[k] = r[k].isoformat()
    return rows


def pending_count() -> int:
    rows = fetch_all("SELECT count(*) AS n FROM outbox_events WHERE status='pending'")
    return rows[0]["n"] if rows else 0


# keep import alias for security module
from backend.security import digest_token as _dt  # noqa: E402

digest_token_bytes = _dt  # type: ignore
# fix: actually define properly above by overriding
import hashlib as _hl  # noqa: E402


def digest_token_bytes(token: str) -> bytes:  # type: ignore[no-redef]
    return _hl.sha256(token.encode("utf-8")).digest()

