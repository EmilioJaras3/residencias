from __future__ import annotations

import uuid
from concurrent.futures import ThreadPoolExecutor

import pytest


def _uid() -> str:
    return str(uuid.uuid4())


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert data["postgres"] and data["mongo"] and data["neo4j"]


def test_login_invalid(client):
    r = client.post("/api/auth/login", json={"username": "nope", "password": "x"})
    assert r.status_code == 401


def test_rbac_student_cannot_create_student(student_client):
    r = student_client.post("/api/students", json={
        "matricula": "X", "nombre": "X", "carrera_id": "10000000-0000-4000-8000-000000000101", "estado": "ACTIVO"
    })
    assert r.status_code == 403


def test_students_list_only_returns_the_signed_in_student(student_client):
    own_id = "10000000-0000-4000-8000-000000000202"
    response = student_client.get("/api/students")
    assert response.status_code == 200
    assert [student["id"] for student in response.json()] == [own_id]

    response = student_client.get(f"/api/students/{own_id}")
    assert response.status_code == 200
    assert response.json()["id"] == own_id


def test_advisor_student_records_are_limited_to_active_assignments(advisor_client):
    assigned = "10000000-0000-4000-8000-000000000201"
    not_assigned = "10000000-0000-4000-8000-000000000202"
    response = advisor_client.get("/api/students", params={"estado": "ACTIVO"})
    assert response.status_code == 200
    assert [student["id"] for student in response.json()] == [assigned]

    assert advisor_client.get(f"/api/students/{assigned}").status_code == 200
    assert advisor_client.get(f"/api/students/{not_assigned}").status_code in (403, 404)


def test_assignment_rejects_closed_project_without_creating_a_record(coord_client):
    # create temporary student
    sid = _uid()
    mat = f"T{uuid.uuid4().hex[:8]}"
    r = coord_client.post("/api/students", json={
        "matricula": mat, "nombre": "Tmp", "carrera_id": "10000000-0000-4000-8000-000000000101", "estado": "ACTIVO"
    })
    assert r.status_code == 200
    sid = r.json()["id"]
    try:
        r2 = coord_client.post("/api/assignments", json={
            "estudiante_id": sid,
            "proyecto_id": "10000000-0000-4000-8000-000000000501",
            "asesor_academico_id": "10000000-0000-4000-8000-000000000301",
            "asesor_empresa_id": "10000000-0000-4000-8000-000000000302",
        })
        assert r2.status_code == 409
        assert r2.json()["detail"]["code"] == "rr003"
        assignments = coord_client.get("/api/assignments", params={"estudiante_id": sid})
        assert assignments.status_code == 200
        assert assignments.json() == []
    finally:
        coord_client.delete(f"/api/students/{sid}")


def test_expediente_flow(coord_client):
    # Coordination has no expediente permission under RD-14, including reads.
    aid = "10000000-0000-4000-8000-000000000701"
    r = coord_client.get(f"/api/expedientes/{aid}")
    assert r.status_code == 403
    rep = {"id_reporte": "rep-api", "periodo": "2026-09", "contenido": {"resumen": "api"}, "evaluaciones": []}
    r2 = coord_client.post(f"/api/expedientes/{aid}/reportes", json=rep)
    assert r2.status_code == 403


def test_recommendations(student_client):
    sid = "10000000-0000-4000-8000-000000000202"
    r = student_client.get(f"/api/graph/recommendations/{sid}")
    assert r.status_code == 200
    data = r.json()
    assert len(data) >= 1
    assert data[0]["proyecto_id"] == "10000000-0000-4000-8000-000000000502"


def test_contact_route(student_client):
    r = student_client.get("/api/graph/contact-route", params={
        "student_id": "10000000-0000-4000-8000-000000000202",
        "company_id": "10000000-0000-4000-8000-000000000402",
    })
    assert r.status_code == 200
    assert r.json()["saltos"] == 2


def test_profile_i01_integrates_three_sources_without_disclosing_peer_records(client):
    from backend.config import SEED_PASSWORD

    login = client.post("/api/auth/login", json={"username": "lucia@redresidencias.upch", "password": SEED_PASSWORD})
    assert login.status_code == 200
    response = client.get("/api/profile/me", params={"student_id": "10000000-0000-4000-8000-000000000202"})
    assert response.status_code == 200
    data = response.json()
    assert all(data[source]["status"] == "available" for source in ("postgresql", "mongodb", "neo4j"))
    assert data["postgresql"]["data"]["student"]["id"].endswith("0201")
    assert data["postgresql"]["data"]["assignment"]["id"].endswith("0701")
    assert data["mongodb"]["data"]["pg_id"].endswith("0701")
    assert any(row["proyecto_id"].endswith("0502") for row in data["neo4j"]["data"]["recommendations"])
    peers = data["neo4j"]["data"]["peers"]
    assert [peer["nombre"] for peer in peers] == ["Mateo Silva"]
    assert set(peers[0]) == {"nombre", "competencias"}
    assert peers[0]["competencias"]


def test_profile_is_not_available_to_coordination(coord_client):
    assert coord_client.get("/api/profile/me").status_code == 403


def test_outbox_diff_run(coord_client):
    r = coord_client.get("/api/outbox/diff")
    assert r.status_code == 200
    r2 = coord_client.post("/api/outbox/run")
    assert r2.status_code == 200
    r3 = coord_client.post("/api/outbox/reconcile")
    assert r3.status_code == 200


def test_project_mutation_rolls_back_when_the_outbox_insert_fails(coord_client, monkeypatch):
    from backend.repositories import relational

    problem = "simulated event insert failure"
    name = f"Rollback {uuid.uuid4().hex[:8]}"

    def reject_event(*args, **kwargs):
        raise RuntimeError(problem)

    monkeypatch.setattr(relational, "_insert_outbox_event", reject_event)
    before = coord_client.get("/api/outbox").json()
    response = coord_client.post(
        "/api/projects",
        json={
            "nombre": name,
            "modalidad": "RESIDENCIA",
            "cupo": 1,
            "empresa_id": "10000000-0000-4000-8000-000000000401",
            "estado": "ABIERTO",
        },
    )

    assert response.status_code == 500
    assert problem not in response.text
    assert all(project["nombre"] != name for project in coord_client.get("/api/projects").json())
    assert coord_client.get("/api/outbox").json() == before


def test_concurrent_reports_preserve_one_per_month(advisor_client):
    path = "/api/expedientes/10000000-0000-4000-8000-000000000701"
    current = advisor_client.get(path)
    assert current.status_code == 200
    used_periods = {r["periodo"] for r in current.json()["reportes"]}
    month = next(f"2099-{i:02d}" for i in range(1, 13) if f"2099-{i:02d}" not in used_periods)
    reports = [
        {"id_reporte": _uid(), "periodo": month, "contenido": {"resumen": "prueba de concurrencia"}, "evaluaciones": []}
        for _ in range(2)
    ]

    try:
        with ThreadPoolExecutor(max_workers=2) as executor:
            responses = list(executor.map(lambda report: advisor_client.post(f"{path}/reportes", json=report), reports))
        assert sorted(response.status_code for response in responses) == [200, 409]
        saved = advisor_client.get(path)
        assert saved.status_code == 200
        assert len([r for r in saved.json()["reportes"] if r["periodo"] == month]) == 1
    finally:
        for report in reports:
            advisor_client.delete(f"{path}/reportes/{report['id_reporte']}")


def test_graph_cleanup_prunes_empty_projections_but_preserves_native_edges():
    from backend.db import neo4j_driver
    from backend.repositories.graph import delete_entity_node

    removable, protected, company, competence = (_uid() for _ in range(4))
    fixture_ids = [removable, protected, company, competence]
    with neo4j_driver().session(database="neo4j") as session:
        try:
            session.run(
                "CREATE (company:entidad:empresa {id: $company}), "
                "(a:entidad:proyecto_residencia {id: $removable}), "
                "(b:entidad:proyecto_residencia {id: $protected}), "
                "(c:entidad:competencia {id: $competence}), "
                "(company)-[:OFRECE_PROYECTO]->(a), "
                "(company)-[:OFRECE_PROYECTO]->(b), (b)-[:REQUIERE_COMPETENCIA]->(c)",
                removable=removable, protected=protected, company=company, competence=competence,
            ).consume()
            delete_entity_node(removable)
            delete_entity_node(protected)
            assert session.run("MATCH (p:entidad {id: $id}) RETURN p", id=removable).single() is None
            assert session.run(
                "MATCH (:entidad {id: $p})-[:REQUIERE_COMPETENCIA]->(:entidad {id: $c}) RETURN 1",
                p=protected, c=competence,
            ).single() is not None
            assert session.run(
                "MATCH (:entidad {id: $c})-[:OFRECE_PROYECTO]->(:entidad {id: $p}) RETURN 1",
                c=company, p=protected,
            ).single() is None
        finally:
            # Only the uniquely identified nodes created by this test are removed.
            session.run("MATCH (n:entidad) WHERE n.id IN $ids DETACH DELETE n", ids=fixture_ids).consume()
