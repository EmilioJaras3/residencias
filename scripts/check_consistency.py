#!/usr/bin/env python3
"""Verificación cruzada de identificadores y proyecciones entre las tres bases.

No modifica datos. Sale con código 1 si encuentra una incoherencia.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from neo4j import GraphDatabase
from pymongo import MongoClient

ROOT = Path(__file__).resolve().parents[1]
FAILURES: list[str] = []


def fail(message: str) -> None:
    FAILURES.append(message)


def pg_connection() -> psycopg.Connection:
    return psycopg.connect(
        host="127.0.0.1",
        port=int(os.environ.get("POSTGRES_PORT", "55433")),
        dbname=os.environ.get("POSTGRES_DB", "redresidencias"),
        user=os.environ.get("POSTGRES_USER", "redresidencias"),
        password=os.environ["POSTGRES_PASSWORD"],
    )


def mongo_database():
    client = MongoClient(
        host="127.0.0.1",
        port=int(os.environ.get("MONGO_PORT", "57018")),
        username=os.environ.get("MONGO_INITDB_ROOT_USERNAME", "redresidencias_admin"),
        password=os.environ["MONGO_PASSWORD"],
        authSource="admin",
    )
    return client, client[os.environ.get("MONGO_DB", "redresidencias")]


def neo4j_driver():
    return GraphDatabase.driver(
        f"bolt://127.0.0.1:{os.environ.get('NEO4J_PORT', '57688')}",
        auth=("neo4j", os.environ["NEO4J_PASSWORD"]),
    )


def main() -> int:
    load_dotenv(ROOT / ".env")

    with pg_connection() as pg:
        with pg.cursor() as cur:
            cur.execute("SELECT id FROM identidad")
            pg_identidad = {str(row[0]) for row in cur.fetchall()}
            cur.execute("SELECT id FROM asignacion")
            pg_asignacion = {str(row[0]) for row in cur.fetchall()}
            cur.execute("SELECT id FROM empresa")
            pg_empresa = {str(row[0]) for row in cur.fetchall()}
            cur.execute("SELECT id FROM carrera")
            pg_carrera = {str(row[0]) for row in cur.fetchall()}
            cur.execute("SELECT id FROM asesor")
            pg_asesor = {str(row[0]) for row in cur.fetchall()}
            cur.execute("SELECT id, empresa_id FROM proyecto_residencia")
            pg_proyecto_empresa = {str(row[0]): str(row[1]) for row in cur.fetchall()}

    mongo_client, mongo_db = mongo_database()
    expedientes = list(mongo_db.expediente.find({}, {"_id": 0}))
    catalogos = list(mongo_db.catalogo_rubricas.find({}, {"_id": 0}))

    for doc in expedientes:
        pg_id = doc.get("pg_id")
        if pg_id not in pg_asignacion:
            fail(f"expediente.pg_id {pg_id} no existe en PostgreSQL.asignacion")
        for reporte in doc.get("reportes", []):
            for evaluacion in reporte.get("evaluaciones", []):
                asesor_id = evaluacion.get("asesor_id")
                if asesor_id not in pg_asesor:
                    fail(f"evaluacion.asesor_id {asesor_id} no existe en PostgreSQL.asesor")
                ref = evaluacion.get("rubrica_ref", {})
                if ref.get("empresa_id") not in pg_empresa:
                    fail(f"rubrica_ref.empresa_id {ref.get('empresa_id')} no existe en PostgreSQL.empresa")
                if ref.get("carrera_id") not in pg_carrera:
                    fail(f"rubrica_ref.carrera_id {ref.get('carrera_id')} no existe en PostgreSQL.carrera")

    versiones = set()
    for doc in catalogos:
        pg_id = doc.get("pg_id")
        if pg_id not in pg_empresa:
            fail(f"catalogo_rubricas.pg_id {pg_id} no existe en PostgreSQL.empresa")
        for version in doc.get("versiones", []):
            key = (pg_id, version.get("carrera_id"), version.get("version_rubrica"))
            versiones.add(key)

    for doc in expedientes:
        for reporte in doc.get("reportes", []):
            for evaluacion in reporte.get("evaluaciones", []):
                ref = evaluacion.get("rubrica_ref", {})
                key = (ref.get("empresa_id"), ref.get("carrera_id"), ref.get("version_rubrica"))
                if key not in versiones:
                    fail(f"rubrica_ref {key} no existe en MongoDB.catalogo_rubricas")

    driver = neo4j_driver()
    try:
        with driver.session(database="neo4j") as session:
            neo_ids = {record["id"] for record in session.run(
                "MATCH (n:entidad) RETURN n.id AS id"
            )}
            for neo_id in neo_ids:
                if neo_id not in pg_identidad:
                    fail(f"Neo4j entidad.id {neo_id} no existe en PostgreSQL.identidad")

            ofertas = list(session.run(
                "MATCH (e:empresa)-[:OFRECE_PROYECTO]->(p:proyecto_residencia) "
                "RETURN e.id AS empresa, p.id AS proyecto"
            ))
            for record in ofertas:
                expected = pg_proyecto_empresa.get(record["proyecto"])
                if expected != record["empresa"]:
                    fail(
                        f"OFRECE_PROYECTO {record['empresa']}->{record['proyecto']} "
                        f"no coincide con PostgreSQL ({expected})"
                    )

            directions = list(session.run(
                "MATCH (a)-[r]->(b) "
                "RETURN type(r) AS tipo, labels(a) AS origen, labels(b) AS destino, "
                "a.id AS a, b.id AS b"
            ))
            expected = {
                "TIENE_COMPETENCIA": ("estudiante", "competencia"),
                "REQUIERE_COMPETENCIA": ("proyecto_residencia", "competencia"),
                "CONOCE_EGRESADO": ("estudiante", "egresado"),
                "VINCULADO_A": ("egresado", "empresa"),
                "OFRECE_PROYECTO": ("empresa", "proyecto_residencia"),
            }
            for record in directions:
                tipo = record["tipo"]
                if tipo not in expected:
                    fail(f"tipo de relación no modelado: {tipo}")
                    continue
                origen_ok, destino_ok = expected[tipo]
                if origen_ok not in record["origen"]:
                    fail(f"{tipo} {record['a']} no sale de {origen_ok}: {record['origen']}")
                if destino_ok not in record["destino"]:
                    fail(f"{tipo} {record['b']} no llega a {destino_ok}: {record['destino']}")

            orphan_count = session.run(
                "MATCH (n) WHERE NOT n:entidad OR n.id IS NULL RETURN count(n) AS total"
            ).single()["total"]
            if orphan_count:
                fail(f"Neo4j tiene {orphan_count} nodos sin identidad canónica")

            label_counts = {
                record["etiqueta"]: record["total"]
                for record in session.run(
                    "MATCH (n) UNWIND labels(n) AS etiqueta "
                    "RETURN etiqueta, count(*) AS total"
                )
            }
            rel_counts = {
                record["tipo"]: record["total"]
                for record in session.run(
                    "MATCH ()-[r]->() RETURN type(r) AS tipo, count(*) AS total"
                )
            }
    finally:
        driver.close()
        mongo_client.close()

    print("Conteos observados")
    print("  PostgreSQL identidad:", len(pg_identidad))
    print("  PostgreSQL asignacion:", len(pg_asignacion))
    print("  MongoDB expediente:", len(expedientes))
    print("  MongoDB catalogo_rubricas:", len(catalogos))
    print("  Neo4j etiquetas:", dict(sorted(label_counts.items())))
    print("  Neo4j relaciones:", dict(sorted(rel_counts.items())))

    minimum_labels = {"entidad", "estudiante", "egresado", "proyecto_residencia", "empresa", "competencia"}
    minimum_relations = {"TIENE_COMPETENCIA", "REQUIERE_COMPETENCIA", "CONOCE_EGRESADO", "VINCULADO_A", "OFRECE_PROYECTO"}
    if not minimum_labels.issubset(label_counts):
        fail(f"faltan etiquetas mínimas: {minimum_labels - set(label_counts)}")
    if not minimum_relations.issubset(rel_counts):
        fail(f"faltan relaciones mínimas: {minimum_relations - set(rel_counts)}")

    if FAILURES:
        print("\nFALLOS:")
        for item in FAILURES:
            print("  -", item)
        return 1

    print("\nOK: identificadores y proyecciones coherentes entre las tres bases.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
