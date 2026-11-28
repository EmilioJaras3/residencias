#!/usr/bin/env python3
"""Catálogo ejecutable de operaciones (F5).

Ejecuta operaciones normales, de límite y de error contra las tres bases y
preserva evidencia existente creando una salida nueva cuando corresponda.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import uuid
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

import psycopg
from dotenv import load_dotenv
from neo4j import GraphDatabase
from pymongo import MongoClient, errors as mongo_errors

if __package__:
    from .run_catalog_api import evidence_provenance
else:
    from run_catalog_api import evidence_provenance

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

PG = dict(
    host="127.0.0.1",
    port=int(__import__("os").environ.get("POSTGRES_PORT", "55433")),
    dbname=__import__("os").environ.get("POSTGRES_DB", "redresidencias"),
    user=__import__("os").environ.get("POSTGRES_USER", "redresidencias"),
    password=__import__("os").environ["POSTGRES_PASSWORD"],
)
MONGO = dict(
    host="127.0.0.1",
    port=int(__import__("os").environ.get("MONGO_PORT", "57018")),
    username=__import__("os").environ.get("MONGO_INITDB_ROOT_USERNAME", "redresidencias_admin"),
    password=__import__("os").environ["MONGO_PASSWORD"],
    authSource="admin",
)
NEO4J_URI = f"bolt://127.0.0.1:{__import__('os').environ.get('NEO4J_PORT', '57688')}"
NEO4J_AUTH = ("neo4j", __import__("os").environ["NEO4J_PASSWORD"])

CARRERA_AMB = "10000000-0000-4000-8000-000000000101"
EMPRESA_HORIZONTE = "10000000-0000-4000-8000-000000000401"
ASESOR_ACADEMICO = "10000000-0000-4000-8000-000000000301"
ASESOR_EMPRESARIAL = "10000000-0000-4000-8000-000000000302"
ASESOR_EMPRESARIAL_ANDINA = "10000000-0000-4000-8000-000000000303"
PROYECTO_MONITOREO = "10000000-0000-4000-8000-000000000502"
ESTUDIANTE_MATEO = "10000000-0000-4000-8000-000000000202"

RESULTS: list[dict[str, Any]] = []
EXPECTED_DOMAIN_ERRORS = {"OP-REL-06": "RR003", "OP-REL-07": "RR002"}


def validate_domain_error(code: str, detail: dict[str, Any]) -> bool:
    """Require the specific business error promised by a negative case."""
    return detail.get("rechazado") is True and detail.get("sqlstate") == EXPECTED_DOMAIN_ERRORS[code]


def record(code: str, name: str, kind: str, ok: bool, detail: Any, elapsed_ms: float) -> None:
    RESULTS.append(
        {
            "code": code,
            "name": name,
            "kind": kind,
            "ok": ok,
            "detail": detail,
            "elapsed_ms": round(elapsed_ms, 2),
            "provenance": evidence_provenance(method="direct database operation"),
        }
    )


def run_op(code: str, name: str, kind: str, fn, validate=None) -> None:
    start = time.perf_counter()
    try:
        detail = fn()
        if validate is not None and not validate(detail):
            raise AssertionError(f"La salida no cumple el contrato esperado: {detail}")
        record(code, name, kind, True, detail, (time.perf_counter() - start) * 1000)
    except Exception as exc:  # noqa: BLE001
        sqlstate = getattr(exc, "sqlstate", None)
        code_exc = getattr(exc, "code", None)
        detail = {
            "error": type(exc).__name__,
            "message": "operation failed; exception text omitted to protect configuration values",
            "sqlstate": sqlstate,
            "mongo_code": code_exc,
        }
        record(code, name, kind, False, detail, (time.perf_counter() - start) * 1000)


def new_id() -> str:
    return str(uuid.uuid4())


def evidence_output() -> Path:
    """Keep archived evidence immutable; choose a timestamped sibling if it exists."""
    directory = ROOT / "docs" / "pruebas" / "evidencias"
    output = directory / "f5_catalogo.json"
    if output.exists():
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        output = directory / f"f5_catalogo_{stamp}.json"
    return output


# ---------- Relacionales ----------
def r1_listar_estudiantes() -> dict:
    with psycopg.connect(**PG) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, matricula, nombre, estado FROM estudiante "
                "WHERE carrera_id = %s ORDER BY matricula",
                (CARRERA_AMB,),
            )
            rows = cur.fetchall()
    return {"total": len(rows), "estudiantes": [str(r[0]) for r in rows]}


def r2_crear_estudiante_ok() -> dict:
    sid = new_id()
    matricula = f"CAT{uuid.uuid4().hex[:8]}"
    with psycopg.connect(**PG) as conn:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO identidad (id, tipo) VALUES (%s, 'ESTUDIANTE')", (sid,))
            cur.execute(
                "INSERT INTO estudiante (id, matricula, nombre, carrera_id, estado) "
                "VALUES (%s, %s, 'Catálogo', %s, 'ACTIVO')",
                (sid, matricula, CARRERA_AMB),
            )
        conn.commit()
        with conn.cursor() as cur:
            cur.execute("DELETE FROM estudiante WHERE id = %s", (sid,))
            cur.execute("DELETE FROM identidad WHERE id = %s", (sid,))
        conn.commit()
    return {"creado_y_limpiado": sid, "matricula": matricula}


def r3_fk_estudiante_carrera() -> dict:
    sid = new_id()
    with psycopg.connect(**PG) as conn:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO identidad (id, tipo) VALUES (%s, 'ESTUDIANTE')", (sid,))
            try:
                cur.execute(
                    "INSERT INTO estudiante (id, matricula, nombre, carrera_id, estado) "
                    "VALUES (%s, %s, 'X', %s, 'ACTIVO')",
                    (sid, f"X{uuid.uuid4().hex[:8]}", new_id()),
                )
            except psycopg.errors.ForeignKeyViolation as exc:
                conn.rollback()
                cur.execute("DELETE FROM identidad WHERE id = %s", (sid,))
                conn.commit()
                return {"rechazado": True, "sqlstate": exc.sqlstate}
    raise AssertionError("se esperaba FK violation")


def r4_consultar_cupo() -> dict:
    with psycopg.connect(**PG) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT cupo, count(*) FILTER (WHERE a.estado='ACTIVA') "
                "FROM proyecto_residencia p LEFT JOIN asignacion a ON a.proyecto_id=p.id "
                "WHERE p.id=%s GROUP BY p.cupo",
                (PROYECTO_MONITOREO,),
            )
            cupo, ocupacion = cur.fetchone()
    return {"proyecto": PROYECTO_MONITOREO, "cupo": cupo, "ocupacion_activa": ocupacion}


def r5_crear_asignacion_ok() -> dict:
    sid = new_id()
    aid = None
    with psycopg.connect(**PG) as conn:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO identidad (id, tipo) VALUES (%s, 'ESTUDIANTE')", (sid,))
            cur.execute(
                "INSERT INTO estudiante (id, matricula, nombre, carrera_id, estado) "
                "VALUES (%s, %s, 'Catálogo', %s, 'ACTIVO')",
                (sid, f"CAT{uuid.uuid4().hex[:8]}", CARRERA_AMB),
            )
            cur.execute(
                "SELECT fn_crear_asignacion(%s, %s, %s, %s)",
                (sid, PROYECTO_MONITOREO, ASESOR_ACADEMICO, ASESOR_EMPRESARIAL_ANDINA),
            )
            aid = str(cur.fetchone()[0])
            cur.execute("UPDATE asignacion SET estado='CANCELADA' WHERE id=%s", (aid,))
            cur.execute("DELETE FROM asignacion WHERE id=%s", (aid,))
            cur.execute("DELETE FROM estudiante WHERE id=%s", (sid,))
            cur.execute("DELETE FROM identidad WHERE id=%s", (sid,))
            cur.execute("DELETE FROM identidad WHERE id=%s", (aid,))
        conn.commit()
    return {"asignacion_creada_y_limpiada": aid}


def r6_proyecto_cerrado() -> dict:
    sid = new_id()
    with psycopg.connect(**PG) as conn:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO identidad (id, tipo) VALUES (%s, 'ESTUDIANTE')", (sid,))
            cur.execute(
                "INSERT INTO estudiante (id, matricula, nombre, carrera_id, estado) "
                "VALUES (%s, %s, 'Catálogo', %s, 'ACTIVO')",
                (sid, f"CAT{uuid.uuid4().hex[:8]}", CARRERA_AMB),
            )
            # El proyecto 0501 está cerrado; este caso valida RR003, no el cupo agotado RR001.
            try:
                cur.execute(
                    "SELECT fn_crear_asignacion(%s, %s, %s, %s)",
                    (sid, "10000000-0000-4000-8000-000000000501", ASESOR_ACADEMICO, ASESOR_EMPRESARIAL),
                )
            except psycopg.Error as exc:
                conn.rollback()
                cur.execute("DELETE FROM estudiante WHERE id=%s", (sid,))
                cur.execute("DELETE FROM identidad WHERE id=%s", (sid,))
                conn.commit()
                return {"rechazado": True, "sqlstate": exc.sqlstate, "proyecto": "0501 (CERRADO)"}
    raise AssertionError("se esperaba RR003 para un proyecto cerrado")


def r7_asignacion_duplicada() -> dict:
    # Mateo ya no tiene activa; usamos Lucía (0201) que sí tiene activa
    lucia = "10000000-0000-4000-8000-000000000201"
    with psycopg.connect(**PG) as conn:
        with conn.cursor() as cur:
            try:
                cur.execute(
                    "SELECT fn_crear_asignacion(%s, %s, %s, %s)",
                    (lucia, PROYECTO_MONITOREO, ASESOR_ACADEMICO, ASESOR_EMPRESARIAL_ANDINA),
                )
            except psycopg.Error as exc:
                conn.rollback()
                return {"rechazado": True, "sqlstate": exc.sqlstate, "estudiante": lucia}
    raise AssertionError("se esperaba RR002")


def r8_historial_estudiante() -> dict:
    lucia = "10000000-0000-4000-8000-000000000201"
    with psycopg.connect(**PG) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT a.id, a.estado, p.nombre FROM asignacion a "
                "JOIN proyecto_residencia p ON p.id=a.proyecto_id "
                "WHERE a.estudiante_id=%s ORDER BY a.fecha_asignacion DESC",
                (lucia,),
            )
            rows = cur.fetchall()
    return {"estudiante": lucia, "total": len(rows), "estados": [r[1] for r in rows]}


# ---------- Documentales ----------
def d1_expediente_valido() -> dict:
    pg_id = new_id()
    mongo = MongoClient(**MONGO)
    db = mongo["redresidencias"]
    try:
        doc = {
            "schema_version": 1,
            "pg_id": pg_id,
            "reportes": [
                {
                    "id_reporte": "rep-cat",
                    "periodo": "2026-08",
                    "contenido": {"resumen": "Catálogo"},
                    "evaluaciones": [],
                }
            ],
        }
        db.expediente.insert_one(doc)
        stored = db.expediente.count_documents({"pg_id": pg_id})
        db.expediente.delete_many({"pg_id": pg_id})
        return {"insertado_y_limpiado": True, "documentos_verificados": stored}
    finally:
        mongo.close()


def d2_expediente_por_pg_id() -> dict:
    mongo = MongoClient(**MONGO)
    db = mongo["redresidencias"]
    try:
        doc = db.expediente.find_one(
            {"pg_id": "10000000-0000-4000-8000-000000000701"}, {"_id": 0, "pg_id": 1, "reportes": 1}
        )
        return {"pg_id": doc["pg_id"], "reportes": len(doc["reportes"])}
    finally:
        mongo.close()


def d3_actualizacion_anidada() -> dict:
    pg_id = new_id()
    mongo = MongoClient(**MONGO)
    db = mongo["redresidencias"]
    try:
        db.expediente.insert_one(
            {
                "schema_version": 1,
                "pg_id": pg_id,
                "reportes": [
                    {
                        "id_reporte": "r1",
                        "periodo": "2026-08",
                        "contenido": {},
                        "evaluaciones": [
                            {
                                "id_evaluacion": "e1",
                                "asesor_id": "10000000-0000-4000-8000-000000000301",
                                "rubrica_ref": {
                                    "empresa_id": EMPRESA_HORIZONTE,
                                    "carrera_id": CARRERA_AMB,
                                    "version_rubrica": 1,
                                },
                                "respuestas": [
                                    {"codigo_criterio": "metodo_ambiental", "valor": "inicial"}
                                ],
                            }
                        ],
                    }
                ],
            }
        )
        result = db.expediente.update_one(
            {"pg_id": pg_id, "reportes.id_reporte": "r1", "reportes.evaluaciones.id_evaluacion": "e1"},
            {"$set": {"reportes.$[r].evaluaciones.$[e].respuestas.$[x].valor": "actualizado"}},
            array_filters=[
                {"r.id_reporte": "r1"},
                {"e.id_evaluacion": "e1"},
                {"x.codigo_criterio": "metodo_ambiental"},
            ],
        )
        db.expediente.delete_many({"pg_id": pg_id})
        return {"modified_count": result.modified_count}
    finally:
        mongo.close()


def d4_periodo_invalido() -> dict:
    pg_id = new_id()
    mongo = MongoClient(**MONGO)
    db = mongo["redresidencias"]
    try:
        try:
            db.expediente.insert_one(
                {
                    "schema_version": 1,
                    "pg_id": pg_id,
                    "reportes": [
                        {
                            "id_reporte": "r",
                            "periodo": "2026-13",
                            "contenido": {},
                            "evaluaciones": [],
                        }
                    ],
                }
            )
        except mongo_errors.WriteError as exc:
            return {"rechazado": True, "code": exc.code}
    finally:
        db.expediente.delete_many({"pg_id": pg_id})
        mongo.close()
    raise AssertionError("se esperaba WriteError")


def d5_pg_id_duplicado() -> dict:
    pg_id = new_id()
    mongo = MongoClient(**MONGO)
    db = mongo["redresidencias"]
    try:
        db.expediente.insert_one({"schema_version": 1, "pg_id": pg_id, "reportes": []})
        try:
            db.expediente.insert_one({"schema_version": 1, "pg_id": pg_id, "reportes": []})
        except mongo_errors.DuplicateKeyError as exc:
            return {"rechazado": True, "code": exc.code}
    finally:
        db.expediente.delete_many({"pg_id": pg_id})
        mongo.close()
    raise AssertionError("se esperaba DuplicateKeyError")


def d6_consultar_rubrica() -> dict:
    mongo = MongoClient(**MONGO)
    db = mongo["redresidencias"]
    try:
        doc = db.catalogo_rubricas.find_one(
            {
                "pg_id": EMPRESA_HORIZONTE,
                "versiones": {
                    "$elemMatch": {
                        "carrera_id": CARRERA_AMB,
                        "version_rubrica": 1,
                    }
                },
            },
            {"_id": 0, "versiones.$": 1},
        )
        version = doc["versiones"][0]
        return {
            "empresa": EMPRESA_HORIZONTE,
            "carrera": CARRERA_AMB,
            "version": version["version_rubrica"],
            "criterios": [c["codigo_criterio"] for c in version["criterios"]],
        }
    finally:
        mongo.close()


# ---------- Grafo ----------
def g1_recomendacion() -> dict:
    driver = GraphDatabase.driver(NEO4J_URI, auth=NEO4J_AUTH)
    try:
        with driver.session(database="neo4j") as session:
            records = list(
                session.run(
                    "MATCH (e:estudiante {id: $id})-[:TIENE_COMPETENCIA]->(c:competencia)"
                    "<-[:REQUIERE_COMPETENCIA]-(p:proyecto_residencia) "
                    "WITH p, count(DISTINCT c) AS coincidencias "
                    "RETURN p.id AS proyecto, coincidencias "
                    "ORDER BY coincidencias DESC, proyecto",
                    id=ESTUDIANTE_MATEO,
                )
            )
        return {
            "estudiante": ESTUDIANTE_MATEO,
            "resultados": [(r["proyecto"], r["coincidencias"]) for r in records],
        }
    finally:
        driver.close()


def g2_ruta_contacto() -> dict:
    driver = GraphDatabase.driver(NEO4J_URI, auth=NEO4J_AUTH)
    try:
        with driver.session(database="neo4j") as session:
            route = session.run(
                "MATCH (i:estudiante {id: $e}), (f:empresa {id: $emp}) "
                "MATCH ruta = shortestPath((i)-[:CONOCE_EGRESADO|VINCULADO_A*]->(f)) "
                "RETURN [n IN nodes(ruta) | n.id] AS nodos, length(ruta) AS saltos",
                e=ESTUDIANTE_MATEO,
                emp="10000000-0000-4000-8000-000000000402",
            ).single()
        return {"nodos": route["nodos"], "saltos": route["saltos"]}
    finally:
        driver.close()


def g3_conteos() -> dict:
    driver = GraphDatabase.driver(NEO4J_URI, auth=NEO4J_AUTH)
    try:
        with driver.session(database="neo4j") as session:
            labels = {
                r["etiqueta"]: r["total"]
                for r in session.run(
                    "MATCH (n) UNWIND labels(n) AS etiqueta "
                    "RETURN etiqueta, count(*) AS total"
                )
            }
            rels = {
                r["tipo"]: r["total"]
                for r in session.run(
                    "MATCH ()-[r]->() RETURN type(r) AS tipo, count(*) AS total"
                )
            }
        return {"etiquetas": labels, "relaciones": rels}
    finally:
        driver.close()


def g4_merge_idempotente() -> dict:
    sid = new_id()
    cid = new_id()
    driver = GraphDatabase.driver(NEO4J_URI, auth=NEO4J_AUTH)
    try:
        with driver.session(database="neo4j") as session:
            for _ in range(2):
                session.run("MERGE (n:entidad {id: $id}) SET n:estudiante", id=sid).consume()
                session.run("MERGE (n:entidad {id: $id}) SET n:competencia", id=cid).consume()
                session.run(
                    "MATCH (a:entidad {id: $a}), (b:entidad {id: $b}) "
                    "MERGE (a)-[:TIENE_COMPETENCIA]->(b)",
                    a=sid,
                    b=cid,
                ).consume()
            nodes = session.run(
                "MATCH (n:entidad) WHERE n.id IN [$a, $b] RETURN count(n) AS total",
                a=sid,
                b=cid,
            ).single()["total"]
            rels = session.run(
                "MATCH (:entidad {id: $a})-[r:TIENE_COMPETENCIA]->(:entidad {id: $b}) "
                "RETURN count(r) AS total",
                a=sid,
                b=cid,
            ).single()["total"]
            session.run(
                "MATCH (n:entidad) WHERE n.id IN [$a, $b] DETACH DELETE n",
                a=sid,
                b=cid,
            ).consume()
        return {"nodos": nodes, "relaciones": rels}
    finally:
        driver.close()


# ---------- Integradas ----------
def i1_coherencia() -> dict:
    # reutiliza check_consistency por subprocess
    import subprocess

    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_consistency.py")],
        capture_output=True,
        text=True,
        cwd=ROOT,
    )
    if result.returncode != 0:
        raise RuntimeError(f"La verificación de coherencia terminó con código {result.returncode}.")
    last = [line for line in result.stdout.splitlines() if line.strip()]
    return {"returncode": result.returncode, "ultima_linea": last[-1] if last else ""}


def main() -> int:
    argparse.ArgumentParser(description=__doc__).parse_args()
    # Relacionales
    run_op("OP-REL-01", "listar estudiantes por carrera", "normal", r1_listar_estudiantes)
    run_op("OP-REL-02", "crear estudiante válido", "normal", r2_crear_estudiante_ok)
    run_op("OP-REL-03", "rechazar estudiante con carrera inexistente", "error", r3_fk_estudiante_carrera)
    run_op("OP-REL-04", "consultar cupo disponible", "normal", r4_consultar_cupo, lambda d: isinstance(d.get("cupo"), int) and isinstance(d.get("ocupacion_activa"), int) and d["ocupacion_activa"] <= d["cupo"])
    run_op("OP-REL-05", "crear asignación válida", "normal", r5_crear_asignacion_ok)
    run_op("OP-REL-06", "rechazar proyecto cerrado", "error", r6_proyecto_cerrado, lambda d: validate_domain_error("OP-REL-06", d))
    run_op("OP-REL-07", "rechazar asignación duplicada", "error", r7_asignacion_duplicada, lambda d: validate_domain_error("OP-REL-07", d))
    run_op("OP-REL-08", "historial de asignaciones", "normal", r8_historial_estudiante)

    # Documentales
    run_op("OP-DOC-01", "expediente válido aceptado", "normal", d1_expediente_valido)
    run_op("OP-DOC-02", "leer expediente por pg_id", "normal", d2_expediente_por_pg_id)
    run_op("OP-DOC-03", "actualización anidada de respuesta", "normal", d3_actualizacion_anidada)
    run_op("OP-DOC-04", "rechazar periodo inválido", "error", d4_periodo_invalido)
    run_op("OP-DOC-05", "rechazar pg_id duplicado", "error", d5_pg_id_duplicado)
    run_op("OP-DOC-06", "consultar rúbrica por empresa+carrera+versión", "normal", d6_consultar_rubrica)

    # Grafo
    run_op("OP-GRA-01", "recomendación por competencias", "normal", g1_recomendacion)
    run_op("OP-GRA-02", "ruta de contacto", "normal", g2_ruta_contacto)
    run_op("OP-GRA-03", "conteos por etiqueta y relación", "normal", g3_conteos)
    run_op("OP-GRA-04", "MERGE idempotente", "normal", g4_merge_idempotente)

    # Integradas
    run_op("OP-INT-01", "coherencia entre bases", "integracion", i1_coherencia)

    output = evidence_output()
    output.write_text(json.dumps(RESULTS, indent=2, ensure_ascii=False), encoding="utf-8")
    ok = sum(1 for r in RESULTS if r["ok"])
    print(f"Catálogo ejecutado: {ok}/{len(RESULTS)} operaciones OK")
    print(f"Evidencia: {output}")
    for r in RESULTS:
        print(f"  {r['code']}: {'OK' if r['ok'] else 'FAIL'} - {r['name']}")
    return 0 if ok == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
