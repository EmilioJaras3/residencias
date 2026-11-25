from __future__ import annotations

import uuid

import neo4j
import pytest

ESTUDIANTE_MATEO = "10000000-0000-4000-8000-000000000202"
ESTUDIANTE_ANA = "10000000-0000-4000-8000-000000000203"
EMPRESA_ANDINA = "10000000-0000-4000-8000-000000000402"
EMPRESA_HORIZONTE = "10000000-0000-4000-8000-000000000401"
PROYECTO_MONITOREO = "10000000-0000-4000-8000-000000000502"
PROYECTO_CARTOGRAFIA = "10000000-0000-4000-8000-000000000503"
COMPETENCIA_SIG = "10000000-0000-4000-8000-000000000601"


def new_id() -> str:
    return str(uuid.uuid4())


def test_duplicado_entidad_id_rechazado(neo4j_driver):
    with neo4j_driver.session(database="neo4j") as session:
        with pytest.raises(neo4j.exceptions.ClientError) as exc:
            session.run(
                "CREATE (n:entidad {id: $id})",
                id=ESTUDIANTE_MATEO,
            ).consume()
    assert "ConstraintValidationFailed" in str(exc.value.code)


def test_merge_idempotente_de_nodo_y_relacion(neo4j_driver):
    student_id = new_id()
    competence_id = new_id()
    try:
        with neo4j_driver.session(database="neo4j") as session:
            for _ in range(2):
                session.run(
                    "MERGE (e:entidad {id: $id}) SET e:estudiante",
                    id=student_id,
                ).consume()
                session.run(
                    "MERGE (e:entidad {id: $id}) SET e:competencia",
                    id=competence_id,
                ).consume()
                session.run(
                    "MATCH (a:entidad {id: $a}), (b:entidad {id: $b}) "
                    "MERGE (a)-[:TIENE_COMPETENCIA]->(b)",
                    a=student_id,
                    b=competence_id,
                ).consume()
            nodes = session.run(
                "MATCH (n:entidad) WHERE n.id IN [$a, $b] RETURN count(n) AS total",
                a=student_id,
                b=competence_id,
            ).single()["total"]
            rels = session.run(
                "MATCH (:entidad {id: $a})-[r:TIENE_COMPETENCIA]->(:entidad {id: $b}) "
                "RETURN count(r) AS total",
                a=student_id,
                b=competence_id,
            ).single()["total"]
        assert nodes == 2
        assert rels == 1
    finally:
        with neo4j_driver.session(database="neo4j") as session:
            session.run(
                "MATCH (n:entidad) WHERE n.id IN [$a, $b] DETACH DELETE n",
                a=student_id,
                b=competence_id,
            ).consume()


def test_conteos_de_semilla(neo4j_driver):
    expected_labels = {
        "entidad": 12,
        "estudiante": 3,
        "egresado": 1,
        "proyecto_residencia": 3,
        "empresa": 2,
        "competencia": 4,
    }
    expected_rels = {
        "TIENE_COMPETENCIA": 6,
        "REQUIERE_COMPETENCIA": 6,
        "CONOCE_EGRESADO": 1,
        "VINCULADO_A": 1,
        "OFRECE_PROYECTO": 3,
    }
    with neo4j_driver.session(database="neo4j") as session:
        labels = {
            record["etiqueta"]: record["total"]
            for record in session.run(
                "MATCH (n) UNWIND labels(n) AS etiqueta "
                "RETURN etiqueta, count(*) AS total"
            )
        }
        rels = {
            record["tipo"]: record["total"]
            for record in session.run(
                "MATCH ()-[r]->() RETURN type(r) AS tipo, count(*) AS total"
            )
        }
    assert labels == expected_labels
    assert rels == expected_rels


def test_sin_nodos_huerfanos(neo4j_driver):
    with neo4j_driver.session(database="neo4j") as session:
        total = session.run(
            "MATCH (n) WHERE NOT n:entidad OR n.id IS NULL RETURN count(n) AS total"
        ).single()["total"]
    assert total == 0


def test_direcciones_de_relaciones(neo4j_driver):
    expected = {
        "TIENE_COMPETENCIA": ("estudiante", "competencia"),
        "REQUIERE_COMPETENCIA": ("proyecto_residencia", "competencia"),
        "CONOCE_EGRESADO": ("estudiante", "egresado"),
        "VINCULADO_A": ("egresado", "empresa"),
        "OFRECE_PROYECTO": ("empresa", "proyecto_residencia"),
    }
    with neo4j_driver.session(database="neo4j") as session:
        records = list(session.run(
            "MATCH (a)-[r]->(b) "
            "RETURN type(r) AS tipo, labels(a) AS origen, labels(b) AS destino"
        ))
    assert records
    for record in records:
        origen, destino = expected[record["tipo"]]
        assert origen in record["origen"], record
        assert destino in record["destino"], record


def test_recomendacion_g01(neo4j_driver):
    with neo4j_driver.session(database="neo4j") as session:
        records = list(session.run(
            "MATCH (e:estudiante {id: $estudiante_id})-[:TIENE_COMPETENCIA]->(c:competencia) "
            "<-[:REQUIERE_COMPETENCIA]-(p:proyecto_residencia) "
            "WITH p, count(DISTINCT c) AS coincidencias, collect(DISTINCT c.id) AS competencias "
            "RETURN p.id AS proyecto_id, coincidencias, competencias "
            "ORDER BY coincidencias DESC, proyecto_id ASC",
            estudiante_id=ESTUDIANTE_MATEO,
        ))
    by_project = {record["proyecto_id"]: record["coincidencias"] for record in records}
    assert records[0]["proyecto_id"] == PROYECTO_MONITOREO
    assert records[0]["coincidencias"] == 2
    assert by_project[PROYECTO_CARTOGRAFIA] == 1
    assert records.index(next(r for r in records if r["proyecto_id"] == PROYECTO_MONITOREO)) < \
        records.index(next(r for r in records if r["proyecto_id"] == PROYECTO_CARTOGRAFIA))


def test_ruta_contacto_g01(neo4j_driver):
    with neo4j_driver.session(database="neo4j") as session:
        route = session.run(
            "MATCH (inicio:estudiante {id: $estudiante_id}), (fin:empresa {id: $empresa_id}) "
            "MATCH ruta = shortestPath((inicio)-[:CONOCE_EGRESADO|VINCULADO_A*]->(fin)) "
            "RETURN [n IN nodes(ruta) | n.id] AS nodos, length(ruta) AS saltos",
            estudiante_id=ESTUDIANTE_MATEO,
            empresa_id=EMPRESA_ANDINA,
        ).single()
        direct = session.run(
            "MATCH (:estudiante {id: $estudiante_id})-[r]->(:empresa {id: $empresa_id}) "
            "RETURN count(r) AS total",
            estudiante_id=ESTUDIANTE_MATEO,
            empresa_id=EMPRESA_ANDINA,
        ).single()["total"]
        no_route = session.run(
            "MATCH (inicio:estudiante {id: $estudiante_id}), (fin:empresa {id: $empresa_id}) "
            "MATCH ruta = shortestPath((inicio)-[:CONOCE_EGRESADO|VINCULADO_A*]->(fin)) "
            "RETURN count(ruta) AS total",
            estudiante_id=ESTUDIANTE_MATEO,
            empresa_id=EMPRESA_HORIZONTE,
        ).single()["total"]
    assert route is not None
    assert route["saltos"] == 2
    assert route["nodos"] == [ESTUDIANTE_MATEO, ESTUDIANTE_ANA, EMPRESA_ANDINA]
    assert direct == 0
    assert no_route == 0


def test_crud_de_relacion_propia(neo4j_driver):
    student_id = new_id()
    competence_id = new_id()
    try:
        with neo4j_driver.session(database="neo4j") as session:
            session.run(
                "MERGE (e:entidad {id: $id}) SET e:estudiante",
                id=student_id,
            ).consume()
            session.run(
                "MERGE (e:entidad {id: $id}) SET e:competencia",
                id=competence_id,
            ).consume()
            session.run(
                "MATCH (a:entidad {id: $a}), (b:entidad {id: $b}) "
                "MERGE (a)-[:TIENE_COMPETENCIA]->(b)",
                a=student_id,
                b=competence_id,
            ).consume()
            count_after_create = session.run(
                "MATCH (:entidad {id: $a})-[:TIENE_COMPETENCIA]->(:entidad {id: $b}) "
                "RETURN count(*) AS total",
                a=student_id,
                b=competence_id,
            ).single()["total"]
            session.run(
                "MATCH (:entidad {id: $a})-[r:TIENE_COMPETENCIA]->(:entidad {id: $b}) "
                "DELETE r",
                a=student_id,
                b=competence_id,
            ).consume()
            count_after_delete = session.run(
                "MATCH (:entidad {id: $a})-[r:TIENE_COMPETENCIA]->(:entidad {id: $b}) "
                "RETURN count(r) AS total",
                a=student_id,
                b=competence_id,
            ).single()["total"]
        assert count_after_create == 1
        assert count_after_delete == 0
    finally:
        with neo4j_driver.session(database="neo4j") as session:
            session.run(
                "MATCH (n:entidad) WHERE n.id IN [$a, $b] DETACH DELETE n",
                a=student_id,
                b=competence_id,
            ).consume()
