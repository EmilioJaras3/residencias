#!/usr/bin/env python3
"""Inspección de solo lectura de las tres bases: estructura, conteos y muestras.

Uso:
    python scripts/inspect_databases.py

No modifica datos. Sirve como evidencia reproducible del estado de F4.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from neo4j import GraphDatabase
from pymongo import MongoClient

ROOT = Path(__file__).resolve().parents[1]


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


def inspect_postgres() -> None:
    print("== PostgreSQL ==")
    with pg_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = 'public' ORDER BY table_name"
            )
            print("tablas:", ", ".join(row[0] for row in cur.fetchall()))

            cur.execute(
                "SELECT constraint_type, count(*) FROM information_schema.table_constraints "
                "WHERE table_schema = 'public' GROUP BY constraint_type ORDER BY constraint_type"
            )
            print("restricciones:", dict(cur.fetchall()))

            cur.execute(
                "SELECT indexname FROM pg_indexes "
                "WHERE schemaname = 'public' ORDER BY indexname"
            )
            print("índices:", ", ".join(row[0] for row in cur.fetchall()))

            cur.execute(
                "SELECT pg_get_function_identity_arguments(oid) FROM pg_proc "
                "WHERE proname = 'fn_crear_asignacion'"
            )
            print("fn_crear_asignacion:", cur.fetchone()[0])

            cur.execute(
                "SELECT tipo, count(*) FROM identidad GROUP BY tipo ORDER BY tipo"
            )
            print("identidad:", dict(cur.fetchall()))

            cur.execute(
                "SELECT estado, count(*) FROM asignacion GROUP BY estado ORDER BY estado"
            )
            print("asignacion:", dict(cur.fetchall()))

            cur.execute(
                "SELECT p.nombre, p.cupo, count(a.id) FILTER (WHERE a.estado = 'ACTIVA') "
                "FROM proyecto_residencia p "
                "LEFT JOIN asignacion a ON a.proyecto_id = p.id "
                "GROUP BY p.id, p.nombre, p.cupo ORDER BY p.nombre"
            )
            print("cupos:")
            for nombre, cupo, ocupacion in cur.fetchall():
                print(f"  {nombre}: cupo={cupo} ocupacion_activa={ocupacion}")


def inspect_mongo() -> None:
    print("== MongoDB ==")
    client, db = mongo_database()
    try:
        print("colecciones:", ", ".join(sorted(db.list_collection_names())))
        for name in ("expediente", "catalogo_rubricas"):
            info = db.command("listCollections", filter={"name": name})["cursor"]["firstBatch"][0]
            options = info["options"]
            print(
                f"{name}: documentos={db[name].count_documents({})} "
                f"validationAction={options['validationAction']} "
                f"validationLevel={options['validationLevel']} "
                f"indexes={', '.join(idx['name'] for idx in db[name].list_indexes())}"
            )
        doc = db.expediente.find_one(
            {"pg_id": "10000000-0000-4000-8000-000000000701"}, {"_id": 0}
        )
        print("expediente 0701:")
        print(json.dumps(doc, indent=2, ensure_ascii=False, default=str))
    finally:
        client.close()


def inspect_neo4j() -> None:
    print("== Neo4j ==")
    driver = neo4j_driver()
    try:
        with driver.session(database="neo4j") as session:
            print("restricciones:")
            for record in session.run(
                "SHOW CONSTRAINTS YIELD name, type, labelsOrTypes, properties "
                "RETURN name, type, labelsOrTypes, properties"
            ):
                print(
                    f"  {record['name']} {record['type']} "
                    f"{record['labelsOrTypes']} {record['properties']}"
                )
            print("etiquetas:")
            for record in session.run(
                "MATCH (n) UNWIND labels(n) AS etiqueta "
                "RETURN etiqueta, count(*) AS total ORDER BY etiqueta"
            ):
                print(f"  {record['etiqueta']}: {record['total']}")
            print("relaciones:")
            for record in session.run(
                "MATCH ()-[r]->() RETURN type(r) AS tipo, count(*) AS total ORDER BY tipo"
            ):
                print(f"  {record['tipo']}: {record['total']}")
            print("recomendación Mateo (0202):")
            for record in session.run(
                "MATCH (e:estudiante {id: $id})-[:TIENE_COMPETENCIA]->(c:competencia)"
                "<-[:REQUIERE_COMPETENCIA]-(p:proyecto_residencia) "
                "WITH p, count(DISTINCT c) AS coincidencias "
                "RETURN p.id AS proyecto, coincidencias "
                "ORDER BY coincidencias DESC, proyecto",
                id="10000000-0000-4000-8000-000000000202",
            ):
                print(f"  {record['proyecto']}: {record['coincidencias']}")
            route = session.run(
                "MATCH (i:estudiante {id: $e}), (f:empresa {id: $emp}) "
                "MATCH ruta = shortestPath((i)-[:CONOCE_EGRESADO|VINCULADO_A*]->(f)) "
                "RETURN [n IN nodes(ruta) | n.id] AS nodos, length(ruta) AS saltos",
                e="10000000-0000-4000-8000-000000000202",
                emp="10000000-0000-4000-8000-000000000402",
            ).single()
            print(f"ruta Mateo -> Andina: {route['nodos']} saltos={route['saltos']}")
    finally:
        driver.close()


def main() -> int:
    load_dotenv(ROOT / ".env")
    inspect_postgres()
    inspect_mongo()
    inspect_neo4j()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
