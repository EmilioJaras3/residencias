from __future__ import annotations

from backend.db import pg_conn
from backend.repositories import document as doc_repo
from backend.repositories import graph as graph_repo
from backend.repositories import relational as rel_repo


def run_dispatcher(limit: int = 100) -> dict:
    processed = 0
    failed = 0
    considered = 0
    # A row lock is held through the bounded, idempotent projection. If the
    # process exits, PostgreSQL releases it and the same row is claimable again.
    for _ in range(max(0, min(limit, 100))):
        conn = pg_conn()
        ev = None
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT id, event_type, aggregate_type, aggregate_id, payload, attempts "
                    "FROM outbox_events "
                    "WHERE status IN ('pending', 'processing') AND available_at <= now() "
                    "AND attempts < 5 ORDER BY available_at, created_at "
                    "LIMIT 1 FOR UPDATE SKIP LOCKED"
                )
                row = cur.fetchone()
                if row is None:
                    conn.rollback()
                    break
                ev = dict(zip((column.name for column in cur.description), row))
                considered += 1
                _apply_event(ev)
                cur.execute(
                    "UPDATE outbox_events SET status='processed', attempts=attempts+1, "
                    "processed_at=now(), last_error=NULL WHERE id=%s",
                    (ev["id"],),
                )
            conn.commit()
            processed += 1
        except Exception as exc:  # noqa: BLE001
            conn.rollback()
            try:
                # Do not persist driver/server text: SQLSTATE or exception class
                # is enough to diagnose without leaking connection details.
                error_code = getattr(exc, "sqlstate", None) or type(exc).__name__
                if ev is not None:
                    with conn.cursor() as cur:
                        cur.execute(
                            "UPDATE outbox_events SET attempts=attempts+1, "
                            "status=CASE WHEN attempts+1 >= 5 THEN 'failed' ELSE 'pending' END, "
                            "available_at=now() + CASE attempts WHEN 0 THEN interval '1 second' "
                            "WHEN 1 THEN interval '2 seconds' WHEN 2 THEN interval '4 seconds' "
                            "ELSE interval '8 seconds' END, last_error=%s WHERE id=%s "
                            "AND status IN ('pending', 'processing')",
                            (f"projection_error:{error_code}", ev["id"]),
                        )
                    conn.commit()
            except Exception:
                conn.rollback()
            failed += 1
    return {"processed": processed, "failed": failed, "considered": considered}


def _apply_event(ev: dict) -> None:
    et = ev["event_type"]
    # PostgreSQL returns UUID objects; the projection keys are stored as strings.
    aggregate_id = str(ev["aggregate_id"])
    if et.startswith("proyecto."):
        pid = aggregate_id
        if et == "proyecto.eliminado":
            graph_repo.delete_entity_node(pid)
            return
        proj = rel_repo.get_proyecto(pid)
        if proj is None:
            return
        graph_repo.create_entity_node(pid, "proyecto_residencia")
        graph_repo.create_entity_node(proj["empresa_id"], "empresa")
        graph_repo.sync_ofrece_proyecto(proj["empresa_id"], pid, True)
    elif et == "asignacion.creada":
        aid = aggregate_id
        doc_repo.create_expediente(aid)
    elif et == "asignacion.eliminada":
        pass


def diff() -> dict:
    missing = []
    extra = []
    # Neo4j OFRECE_PROYECTO vs PG
    pg_ofertas = set()
    for p in rel_repo.list_proyectos():
        pg_ofertas.add((p["empresa_id"], p["id"]))
    neo_available = True
    try:
        neo_ofertas = graph_repo.all_ofertas()
    except Exception:  # noqa: BLE001
        neo_available = False
        neo_ofertas = set()
    if neo_available:
        for item in pg_ofertas - neo_ofertas:
            missing.append({"source": "neo4j", "entity": "OFRECE_PROYECTO", "id": item[1], "issue": f"falta arista {item[0]}->{item[1]}"})
        for item in neo_ofertas - pg_ofertas:
            extra.append({"source": "neo4j", "entity": "OFRECE_PROYECTO", "id": item[1], "issue": f"arista huérfana {item[0]}->{item[1]}"})
    else:
        missing.append({"source": "neo4j", "entity": "engine", "id": "neo4j", "issue": "motor no disponible"})
    # Mongo expedientes vs PG asignaciones
    pg_assignments = {a["id"] for a in rel_repo.list_asignaciones()}
    mongo_available = True
    try:
        mongo_assignments = doc_repo.all_expediente_pg_ids()
        refs = doc_repo.all_rubrica_refs()
        expedientes = doc_repo.list_expedientes()
    except Exception:  # noqa: BLE001
        mongo_available = False
        mongo_assignments = set()
    if mongo_available:
        for aid in pg_assignments - mongo_assignments:
            missing.append({"source": "mongo", "entity": "expediente", "id": aid, "issue": "falta expediente derivado"})
        for aid in mongo_assignments - pg_assignments:
            extra.append({"source": "mongo", "entity": "expediente", "id": aid, "issue": "expediente huérfano"})
        # Mongo rubrica refs validity
        for doc in expedientes:
            for rep in doc.get("reportes", []):
                for eva in rep.get("evaluaciones", []):
                    ref = eva.get("rubrica_ref", {})
                    key = (ref.get("empresa_id"), ref.get("carrera_id"), ref.get("version_rubrica"))
                    if key not in refs:
                        missing.append({"source": "mongo", "entity": "rubrica_ref", "id": doc["pg_id"], "issue": f"versión inexistente {key}"})
    else:
        missing.append({"source": "mongo", "entity": "engine", "id": "mongo", "issue": "motor no disponible"})
    ok = (not missing and not extra) and mongo_available and neo_available
    return {"missing_in_derived": missing, "extra_in_derived": extra, "ok": ok, "neo4j_available": neo_available, "mongo_available": mongo_available}


def reconcile() -> dict:
    d = diff()
    repaired = 0
    # Repair only engines that were successfully inspected. Unavailable motors
    # remain explicit in diff_after rather than being treated as empty.
    pg_ofertas = {(p["empresa_id"], p["id"]) for p in rel_repo.list_proyectos()}
    unavailable = [name for name in ("mongo", "neo4j") if not d.get(f"{name}_available", True)]
    if "neo4j" not in unavailable:
        try:
            neo_ofertas = graph_repo.all_ofertas()
            for company, project in pg_ofertas - neo_ofertas:
                proj = rel_repo.get_proyecto(project)
                if proj:
                    graph_repo.create_entity_node(project, "proyecto_residencia")
                    graph_repo.create_entity_node(company, "empresa")
                    graph_repo.sync_ofrece_proyecto(company, project, True)
                    repaired += 1
            for company, project in neo_ofertas - pg_ofertas:
                graph_repo.sync_ofrece_proyecto(company, project, False)
                repaired += 1
        except Exception:  # noqa: BLE001
            unavailable.append("neo4j")
    # Mongo missing expedientes
    pg_assignments = {a["id"] for a in rel_repo.list_asignaciones()}
    if "mongo" not in unavailable:
        try:
            mongo_assignments = doc_repo.all_expediente_pg_ids()
            for aid in pg_assignments - mongo_assignments:
                doc_repo.create_expediente(aid)
                repaired += 1
        except Exception:  # noqa: BLE001
            unavailable.append("mongo")
    return {"repaired": repaired, "diff_after": diff(), "unavailable": sorted(set(unavailable))}


