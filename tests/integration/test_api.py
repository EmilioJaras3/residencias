from __future__ import annotations

import uuid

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


def test_assignment_create_and_cupo_error(coord_client):
    # create temporary student
    sid = _uid()
    mat = f"T{uuid.uuid4().hex[:8]}"
    r = coord_client.post("/api/students", json={
        "matricula": mat, "nombre": "Tmp", "carrera_id": "10000000-0000-4000-8000-000000000101", "estado": "ACTIVO"
    })
    assert r.status_code == 200
    sid = r.json()["id"]
    # create assignment on closed project 0501 -> RR003
    r2 = coord_client.post("/api/assignments", json={
        "estudiante_id": sid,
        "proyecto_id": "10000000-0000-4000-8000-000000000501",
        "asesor_academico_id": "10000000-0000-4000-8000-000000000301",
        "asesor_empresa_id": "10000000-0000-4000-8000-000000000302",
    })
    assert r2.status_code == 400
    # cleanup student
    coord_client.delete(f"/api/students/{sid}")


def test_expediente_flow(coord_client, student_client):
    # Mateo's assignment is none active; use existing assignment 0701 (Lucía) via coord
    aid = "10000000-0000-4000-8000-000000000701"
    r = coord_client.get(f"/api/expedientes/{aid}")
    assert r.status_code == 200
    # add report
    rep = {"id_reporte": "rep-api", "periodo": "2026-09", "contenido": {"resumen": "api"}, "evaluaciones": []}
    r2 = coord_client.post(f"/api/expedientes/{aid}/reportes", json=rep)
    assert r2.status_code == 200
    assert any(x["id_reporte"] == "rep-api" for x in r2.json()["reportes"])
    # cleanup report
    coord_client.delete(f"/api/expedientes/{aid}/reportes/rep-api")


def test_recommendations(coord_client):
    sid = "10000000-0000-4000-8000-000000000202"
    r = coord_client.get(f"/api/graph/recommendations/{sid}")
    assert r.status_code == 200
    data = r.json()
    assert len(data) >= 1
    assert data[0]["proyecto_id"] == "10000000-0000-4000-8000-000000000502"


def test_contact_route(coord_client):
    r = coord_client.get("/api/graph/contact-route", params={
        "student_id": "10000000-0000-4000-8000-000000000202",
        "company_id": "10000000-0000-4000-8000-000000000402",
    })
    assert r.status_code == 200
    assert r.json()["saltos"] == 2


def test_outbox_diff_run(coord_client):
    r = coord_client.get("/api/outbox/diff")
    assert r.status_code == 200
    r2 = coord_client.post("/api/outbox/run")
    assert r2.status_code == 200
    r3 = coord_client.post("/api/outbox/reconcile")
    assert r3.status_code == 200

