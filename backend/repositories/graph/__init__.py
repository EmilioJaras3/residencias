from __future__ import annotations

from backend.db import neo4j_driver


def entity_present(label: str, entity_id: str) -> bool:
    queries = {
        "estudiante": "MATCH (n:estudiante {id: $id}) RETURN count(n) > 0 AS present",
        "empresa": "MATCH (n:empresa {id: $id}) RETURN count(n) > 0 AS present",
    }
    if label not in queries:
        raise ValueError("unsupported graph label")
    driver = neo4j_driver()
    with driver.session(database="neo4j") as session:
        row = session.run(queries[label], id=entity_id).single()
    return bool(row and row["present"])


def recommend_projects(student_id: str) -> list[dict]:
    driver = neo4j_driver()
    with driver.session(database="neo4j") as session:
        records = list(
            session.run(
                "MATCH (e:estudiante {id: $id})-[:TIENE_COMPETENCIA]->(c:competencia)"
                "<-[:REQUIERE_COMPETENCIA]-(p:proyecto_residencia) "
                "WITH p, count(DISTINCT c) AS coincidencias, collect(DISTINCT c.id) AS competencias "
                "RETURN p.id AS proyecto_id, coincidencias, competencias "
                "ORDER BY coincidencias DESC, proyecto_id ASC",
                id=student_id,
            )
        )
    return [{"proyecto_id": r["proyecto_id"], "coincidencias": r["coincidencias"], "competencias": r["competencias"]} for r in records]


def peers_with_shared_competencies(student_id: str) -> list[dict]:
    """Return peer graph identities and shared competence IDs for a student."""
    driver = neo4j_driver()
    with driver.session(database="neo4j") as session:
        records = list(session.run(
            "MATCH (e:estudiante {id: $id})-[:TIENE_COMPETENCIA]->(c:competencia) "
            "<-[:TIENE_COMPETENCIA]-(peer:estudiante) "
            "WHERE peer.id <> $id "
            "WITH peer, collect(DISTINCT c.id) AS competencias "
            "RETURN peer.id AS estudiante_id, competencias "
            "ORDER BY estudiante_id LIMIT 100",
            id=student_id,
        ))
    return [
        {"estudiante_id": record["estudiante_id"], "competencias": record["competencias"]}
        for record in records
    ]


def contact_route(student_id: str, company_id: str) -> dict:
    driver = neo4j_driver()
    with driver.session(database="neo4j") as session:
        route = session.run(
            "MATCH (i:estudiante {id: $e}), (f:empresa {id: $emp}) "
            "MATCH ruta = shortestPath((i)-[:CONOCE_EGRESADO|VINCULADO_A*]->(f)) "
            "RETURN [n IN nodes(ruta) | n.id] AS nodos, length(ruta) AS saltos",
            e=student_id,
            emp=company_id,
        ).single()
    if route is None:
        return {"nodos": [], "saltos": None, "existe": False}
    return {"nodos": route["nodos"], "saltos": route["saltos"], "existe": True}


def sync_ofrece_proyecto(company_id: str, project_id: str, present: bool) -> None:
    driver = neo4j_driver()
    with driver.session(database="neo4j") as session:
        if present:
            session.run(
                "MATCH (e:entidad {id: $e}), (p:entidad {id: $p}) "
                "MERGE (e)-[:OFRECE_PROYECTO]->(p)",
                e=company_id,
                p=project_id,
            ).consume()
        else:
            session.run(
                "MATCH (e:entidad {id: $e})-[r:OFRECE_PROYECTO]->(p:entidad {id: $p}) DELETE r",
                e=company_id,
                p=project_id,
            ).consume()


def all_ofertas() -> set[tuple[str, str]]:
    driver = neo4j_driver()
    with driver.session(database="neo4j") as session:
        return {
            (r["empresa"], r["proyecto"])
            for r in session.run(
                "MATCH (e:empresa)-[:OFRECE_PROYECTO]->(p:proyecto_residencia) "
                "RETURN e.id AS empresa, p.id AS proyecto"
            )
        }


def create_entity_node(entity_id: str, label: str) -> None:
    driver = neo4j_driver()
    with driver.session(database="neo4j") as session:
        session.run(f"MERGE (n:entidad {{id: $id}}) SET n:{label}", id=entity_id).consume()


def delete_entity_node(entity_id: str) -> None:
    """Remove an authoritative project's derived graph projection only."""

    def remove_projection(tx):
        tx.run(
            "MATCH (:entidad:empresa)-[r:OFRECE_PROYECTO]->"
            "(:entidad:proyecto_residencia {id: $id}) DELETE r",
            id=entity_id,
        ).consume()
        # Nodes with native relationships, labels or properties are not removable projections.
        tx.run(
            "MATCH (p:entidad:proyecto_residencia {id: $id}) "
            "WHERE NOT EXISTS { MATCH (p)--() } "
            "AND all(label IN labels(p) WHERE label IN ['entidad', 'proyecto_residencia']) "
            "AND all(prop IN keys(p) WHERE prop = 'id') "
            "DELETE p",
            id=entity_id,
        ).consume()

    driver = neo4j_driver()
    with driver.session(database="neo4j") as session:
        session.execute_write(remove_projection)


def counts() -> dict:
    driver = neo4j_driver()
    with driver.session(database="neo4j") as session:
        labels = {r["etiqueta"]: r["total"] for r in session.run(
            "MATCH (n) UNWIND labels(n) AS etiqueta RETURN etiqueta, count(*) AS total"
        )}
        rels = {r["tipo"]: r["total"] for r in session.run(
            "MATCH ()-[r]->() RETURN type(r) AS tipo, count(*) AS total"
        )}
    return {"labels": labels, "rels": rels}

