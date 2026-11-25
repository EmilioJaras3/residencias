from __future__ import annotations

import psycopg
import pytest

from database.helpers import mongo_kwargs, neo4j_auth, neo4j_uri, pg_kwargs
from neo4j import GraphDatabase
from pymongo import MongoClient

CARRERA_AMB = "10000000-0000-4000-8000-000000000101"
EMPRESA_HORIZONTE = "10000000-0000-4000-8000-000000000401"


@pytest.fixture(scope="module")
def snapshot():
    with psycopg.connect(**pg_kwargs()) as pg:
        with pg.cursor() as cur:
            cur.execute("SELECT id, tipo FROM identidad")
            identidades = {str(row[0]): row[1] for row in cur.fetchall()}
            cur.execute("SELECT id FROM asignacion")
            asignaciones = {str(row[0]) for row in cur.fetchall()}
            cur.execute("SELECT id, empresa_id FROM proyecto_residencia")
            proyectos = {str(row[0]): str(row[1]) for row in cur.fetchall()}
            cur.execute("SELECT id FROM empresa")
            empresas = {str(row[0]) for row in cur.fetchall()}
            cur.execute("SELECT id FROM carrera")
            carreras = {str(row[0]) for row in cur.fetchall()}
            cur.execute("SELECT id FROM asesor")
            asesores = {str(row[0]) for row in cur.fetchall()}

    mongo_client = MongoClient(**mongo_kwargs())
    db = mongo_client["redresidencias"]
    expedientes = list(db.expediente.find({}, {"_id": 0}))
    catalogos = list(db.catalogo_rubricas.find({}, {"_id": 0}))
    mongo_client.close()

    driver = GraphDatabase.driver(neo4j_uri(), auth=neo4j_auth())
    with driver.session(database="neo4j") as session:
        nodos = {
            record["id"]: record["etiquetas"]
            for record in session.run(
                "MATCH (n:entidad) RETURN n.id AS id, labels(n) AS etiquetas"
            )
        }
        ofertas = {
            (record["empresa"], record["proyecto"])
            for record in session.run(
                "MATCH (e:empresa)-[:OFRECE_PROYECTO]->(p:proyecto_residencia) "
                "RETURN e.id AS empresa, p.id AS proyecto"
            )
        }
        competencias_estudiante = {
            (record["estudiante"], record["competencia"])
            for record in session.run(
                "MATCH (e:estudiante)-[:TIENE_COMPETENCIA]->(c:competencia) "
                "RETURN e.id AS estudiante, c.id AS competencia"
            )
        }
    driver.close()

    return {
        "identidades": identidades,
        "asignaciones": asignaciones,
        "proyectos": proyectos,
        "empresas": empresas,
        "carreras": carreras,
        "asesores": asesores,
        "expedientes": expedientes,
        "catalogos": catalogos,
        "nodos": nodos,
        "ofertas": ofertas,
        "competencias_estudiante": competencias_estudiante,
    }


def test_todo_pg_id_documental_existe_en_postgres(snapshot):
    for doc in snapshot["expedientes"]:
        assert doc["pg_id"] in snapshot["asignaciones"], doc["pg_id"]
    for doc in snapshot["catalogos"]:
        assert doc["pg_id"] in snapshot["empresas"], doc["pg_id"]


def test_referencias_documentales_resuelven_en_postgres(snapshot):
    for doc in snapshot["expedientes"]:
        for reporte in doc["reportes"]:
            for evaluacion in reporte["evaluaciones"]:
                assert evaluacion["asesor_id"] in snapshot["asesores"]
                ref = evaluacion["rubrica_ref"]
                assert ref["empresa_id"] in snapshot["empresas"]
                assert ref["carrera_id"] in snapshot["carreras"]


def test_rubrica_ref_apunta_a_version_existente(snapshot):
    versiones = {
        (doc["pg_id"], version["carrera_id"], version["version_rubrica"])
        for doc in snapshot["catalogos"]
        for version in doc["versiones"]
    }
    for doc in snapshot["expedientes"]:
        for reporte in doc["reportes"]:
            for evaluacion in reporte["evaluaciones"]:
                ref = evaluacion["rubrica_ref"]
                key = (ref["empresa_id"], ref["carrera_id"], ref["version_rubrica"])
                assert key in versiones, key


def test_cada_nodo_neo4j_es_identidad_postgres(snapshot):
    for node_id in snapshot["nodos"]:
        assert node_id in snapshot["identidades"], node_id


def test_etiquetas_neo4j_corresponden_al_tipo_pg(snapshot):
    expected = {
        "ESTUDIANTE": "estudiante",
        "EMPRESA": "empresa",
        "PROYECTO_RESIDENCIA": "proyecto_residencia",
        "COMPETENCIA": "competencia",
    }
    for node_id, labels in snapshot["nodos"].items():
        tipo = snapshot["identidades"][node_id]
        if tipo == "CARRERA":
            continue
        assert expected[tipo] in labels, (node_id, tipo, labels)


def test_ofertas_neo4j_reflejan_empresa_de_proyecto_pg(snapshot):
    expected = {(empresa, proyecto) for proyecto, empresa in snapshot["proyectos"].items()}
    assert snapshot["ofertas"] == expected


def test_competencias_de_estudiantes_solo_para_estudiantes(snapshot):
    for estudiante, competencia in snapshot["competencias_estudiante"]:
        assert "estudiante" in snapshot["nodos"][estudiante]
        assert "competencia" in snapshot["nodos"][competencia]


def test_identidad_tipos_sin_duplicados(snapshot):
    tipos = set(snapshot["identidades"].values())
    assert "CARRERA" in tipos
    assert "ESTUDIANTE" in tipos
    assert "ASESOR" in tipos
    assert "ASIGNACION" in tipos
    assert "PROYECTO_RESIDENCIA" in tipos
    assert "EMPRESA" in tipos
    assert "COMPETENCIA" in tipos
