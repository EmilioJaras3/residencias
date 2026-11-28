import inspect

import pytest
from fastapi import HTTPException

from backend.controllers import profile as profile_controller
from backend.repositories import graph as graph_repository
from backend.repositories import relational as relational_repository
from backend.services import profile as profile_service


def test_profile_endpoint_uses_only_authenticated_student(monkeypatch):
    user = {"rol": "ESTUDIANTE", "estudiante_id": "student-own", "asesor_id": None}
    requested = []

    def build_profile(student_id):
        requested.append(student_id)
        return {
            "operation_status": "complete",
            "postgresql": {"status": "available", "data": {"student": None, "assignment": None, "project": None}},
            "mongodb": {"status": "absent_confirmed", "data": None},
            "neo4j": {"status": "available", "data": {"recommendations": [], "peers": []}},
        }

    monkeypatch.setattr(profile_controller, "build_profile", build_profile)
    result = profile_controller.get_my_profile(user)

    assert "student_id" not in inspect.signature(profile_controller.get_my_profile).parameters
    assert requested == ["student-own"]
    assert result["operation_status"] == "complete"


def test_profile_endpoint_rejects_nonstudent_and_missing_student_identity():
    with pytest.raises(HTTPException) as non_student:
        profile_controller.get_my_profile({"rol": "COORDINACION", "estudiante_id": None})
    assert non_student.value.status_code == 403

    with pytest.raises(HTTPException) as missing_identity:
        profile_controller.get_my_profile({"rol": "ESTUDIANTE", "estudiante_id": None})
    assert missing_identity.value.status_code == 403


def test_graph_profile_filters_peers_and_exposes_only_names_and_shared_labels(monkeypatch):
    monkeypatch.setattr(graph_repository, "entity_present", lambda *_: True)
    monkeypatch.setattr(
        graph_repository,
        "peers_with_shared_competencies",
        lambda _student_id: [
            {"estudiante_id": "peer-active", "competencias": ["c1"]},
            {"estudiante_id": "peer-graduate", "competencias": ["c1", "c2"]},
        ],
    )
    monkeypatch.setattr(
        profile_service,
        "recommendations",
        lambda _student_id: [{
            "proyecto_id": "project-1",
            "coincidencias": 1,
            "competencias": ["c1"],
            "proyecto": {"id": "project-1", "nombre": "Project One"},
        }],
    )

    def fetch_all(query, params=()):
        if "FROM estudiante" in query:
            assert tuple(params) == ("peer-active", "peer-graduate")
            return [{"id": "peer-active", "nombre": "Active Peer"}]
        if "FROM competencia" in query:
            return [{"id": "c1", "nombre": "Shared Skill"}]
        raise AssertionError(f"Unexpected query: {query}")

    monkeypatch.setattr(relational_repository, "fetch_all", fetch_all)
    result = profile_service._graph_view("student-own")

    assert result == {
        "recommendations": [{
            "proyecto_id": "project-1",
            "nombre": "Project One",
            "competencias": ["Shared Skill"],
            "coincidencias": 1,
        }],
        "peers": [{"nombre": "Active Peer", "competencias": ["Shared Skill"]}],
    }
