from __future__ import annotations

import json

from backend.db import mongo_db, neo4j_driver
from backend.repositories import document as doc_repo
from backend.repositories import graph as graph_repo
from backend.repositories import relational as rel_repo


def run_dispatcher(limit: int = 100) -> dict:
    events = rel_repo.list_outbox("pending", limit)
    processed = 0
    failed = 0
    for ev in events:
        eid = ev["id"]
        # mark processing
        conn = None
        import psycopg
        from backend.db import pg_conn

        conn = pg_conn()
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE outbox_events SET status='processing', attempts=attempts+1 WHERE id=%s",
                (eid,),
            )
        conn.commit()
        try:
            _apply_event(ev)
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE outbox_events SET status='processed', processed_at=now(), last_error=NULL WHERE id=%s",
                    (eid,),
                )
            conn.commit()
            processed += 1
        except Exception as exc:  # noqa: BLE001
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE outbox_events SET status='pending', last_error=%s WHERE id=%s",
                    (str(exc)[:500], eid),
                )
            conn.commit()
            failed += 1
    return {"processed": processed, "failed": failed, "considered": len(events)}


def _apply_event(ev: dict) -> None:
    et = ev["event_type"]
    payload = json.loads(ev["payload"]) if isinstance(ev["payload"], str) else ev["payload"]
    if et.startswith("proyecto."):
        pid = ev["aggregate_id"]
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
        aid = ev["aggregate_id"]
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
    except Exception:  # noqa: BLE001
        mongo_available = False
        mongo_assignments = set()
    if mongo_available:
        for aid in pg_assignments - mongo_assignments:
            missing.append({"source": "mongo", "entity": "expediente", "id": aid, "issue": "falta expediente derivado"})
        for aid in mongo_assignments - pg_assignments:
            extra.append({"source": "mongo", "entity": "expediente", "id": aid, "issue": "expediente huérfano"})
        # Mongo rubrica refs validity
        refs = doc_repo.all_rubrica_refs()
        for doc in doc_repo.list_expedientes():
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
    # Neo4j missing edges
    pg_ofertas = {(p["empresa_id"], p["id"]) for p in rel_repo.list_proyectos()}
    try:
        neo_ofertas = graph_repo.all_ofertas()
    except Exception:  # noqa: BLE001
        neo_ofertas = set()
    for company, project in pg_ofertas - neo_ofertas:
        proj = rel_repo.get_proyecto(project)
        if proj:
            for attempt in range(5):
                try:
                    graph_repo.create_entity_node(project, "proyecto_residencia")
                    graph_repo.create_entity_node(company, "empresa")
                    graph_repo.sync_ofrece_proyecto(company, project, True)
                    repaired += 1
                    break
                except Exception:  # noqa: BLE001
                    import time
                    time.sleep(2 ** attempt)
    # Neo4j extra edges
    for company, project in neo_ofertas - pg_ofertas:
        graph_repo.sync_ofrece_proyecto(company, project, False)
        repaired += 1
    # Mongo missing expedientes
    pg_assignments = {a["id"] for a in rel_repo.list_asignaciones()}
    try:
        mongo_assignments = doc_repo.all_expediente_pg_ids()
    except Exception:  # noqa: BLE001
        mongo_assignments = set()
    for aid in pg_assignments - mongo_assignments:
        doc_repo.create_expediente(aid)
        repaired += 1
    # Mongo extra expedientes
    for aid in mongo_assignments - pg_assignments:
        from backend.db import mongo_db

        mongo_db().expediente.delete_many({"pg_id": aid})
        repaired += 1
    return {"repaired": repaired, "diff_after": diff()}


