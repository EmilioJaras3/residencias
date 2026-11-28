from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest
from fastapi import HTTPException
from starlette.requests import Request

from backend.controllers import expedientes, graph, health
from backend.deps import csrf_protect, get_current_user
from backend.models import ReportIn
from backend.repositories.document import add_reporte


ASSIGNMENT = {
    "id": "assignment-1",
    "estudiante_id": "student-1",
    "proyecto_id": "project-1",
    "asesor_academico_id": "advisor-1",
    "asesor_empresa_id": None,
}


def _request(method: str, headers: list[tuple[bytes, bytes]] | None = None) -> Request:
    return Request({"type": "http", "method": method, "headers": headers or [], "path": "/"})


def test_coordinacion_cannot_read_expediente():
    with patch.object(expedientes, "get_asignacion", return_value=ASSIGNMENT):
        with pytest.raises(HTTPException) as exc:
            expedientes.get_expediente_route("assignment-1", {"rol": "COORDINACION"})
    assert exc.value.status_code == 403


def test_student_can_read_only_own_expediente():
    with patch.object(expedientes, "get_asignacion", return_value=ASSIGNMENT), \
         patch.object(expedientes, "get_expediente", return_value={"pg_id": "assignment-1"}):
        own = expedientes.get_expediente_route("assignment-1", {"rol": "ESTUDIANTE", "estudiante_id": "student-1"})
        with pytest.raises(HTTPException) as exc:
            expedientes.get_expediente_route("assignment-1", {"rol": "ESTUDIANTE", "estudiante_id": "student-2"})
    assert own["pg_id"] == "assignment-1"
    assert exc.value.status_code == 403


def test_advisor_must_be_associated_to_read_expediente():
    with patch.object(expedientes, "get_asignacion", return_value=ASSIGNMENT), \
         patch.object(expedientes, "get_asesor", return_value={"id": "advisor-1", "tipo_asesor": "ACADEMICO"}), \
         patch.object(expedientes, "get_proyecto", return_value={"id": "project-1", "empresa_id": "company-1"}), \
         patch.object(expedientes, "get_expediente", return_value={"pg_id": "assignment-1"}):
        linked = expedientes.get_expediente_route("assignment-1", {"rol": "ASESOR", "asesor_id": "advisor-1"})
        with pytest.raises(HTTPException) as exc:
            expedientes.get_expediente_route("assignment-1", {"rol": "ASESOR", "asesor_id": "advisor-2"})
    assert linked["pg_id"] == "assignment-1"
    assert exc.value.status_code == 403


def test_reading_missing_expediente_does_not_create_one():
    with patch.object(expedientes, "get_asignacion", return_value=ASSIGNMENT), \
         patch.object(expedientes, "get_asesor", return_value={"id": "advisor-1", "tipo_asesor": "ACADEMICO"}), \
         patch.object(expedientes, "get_proyecto", return_value={"id": "project-1", "empresa_id": "company-1"}), \
         patch.object(expedientes, "get_expediente", return_value=None), \
         patch("backend.repositories.document.create_expediente") as create:
        with pytest.raises(HTTPException) as exc:
            expedientes.get_expediente_route("assignment-1", {"rol": "ASESOR", "asesor_id": "advisor-1"})
    assert exc.value.status_code == 404
    assert "pending" in exc.value.detail
    create.assert_not_called()


def test_enterprise_advisor_must_still_belong_to_project_company():
    assignment = {**ASSIGNMENT, "asesor_academico_id": "academic-1", "asesor_empresa_id": "advisor-1"}
    with patch.object(expedientes, "get_asignacion", return_value=assignment), \
         patch.object(expedientes, "get_asesor", return_value={"id": "advisor-1", "tipo_asesor": "EMPRESARIAL", "empresa_id": "other-company"}), \
         patch.object(expedientes, "get_proyecto", return_value={"id": "project-1", "empresa_id": "company-1"}):
        with pytest.raises(HTTPException) as exc:
            expedientes.get_expediente_route("assignment-1", {"rol": "ASESOR", "asesor_id": "advisor-1"})
    assert exc.value.status_code == 403


def test_report_period_must_be_year_month():
    with pytest.raises(ValueError):
        ReportIn(id_reporte="r1", periodo="2026-13")


def test_add_report_uses_atomic_month_predicate_without_upsert():
    collection = MagicMock()
    collection.update_one.return_value.modified_count = 0
    report = {"id_reporte": "r1", "periodo": "2026-09"}
    with patch("backend.repositories.document.mongo_db", return_value=MagicMock(expediente=collection)):
        assert add_reporte("assignment-1", report) is None
    args, kwargs = collection.update_one.call_args
    assert args[0]["pg_id"] == "assignment-1"
    assert args[0]["$nor"] == [{"reportes.periodo": "2026-09"}, {"reportes.id_reporte": "r1"}]
    assert args[1] == {"$push": {"reportes": report}}
    assert kwargs["upsert"] is False


def test_unsafe_authenticated_request_requires_csrf_cookie_and_header():
    request = _request("POST", [(b"cookie", b"rr_session=session; rr_csrf=token")])
    with patch("backend.deps.current_user", return_value={"rol": "ASESOR"}):
        with pytest.raises(HTTPException) as exc:
            get_current_user(request)
    assert exc.value.status_code == 403


def test_csrf_rejects_untrusted_origin_but_allows_configured_origin():
    with patch("backend.deps.CORS_ORIGINS", ["http://localhost:5173"]):
        bad = _request("POST", [(b"cookie", b"rr_csrf=token"), (b"x-csrf-token", b"token"), (b"origin", b"https://attacker.example")])
        with pytest.raises(HTTPException) as exc:
            csrf_protect(bad)
        assert exc.value.status_code == 403
        good = _request("POST", [(b"cookie", b"rr_csrf=token"), (b"x-csrf-token", b"token"), (b"origin", b"http://localhost:5173")])
        csrf_protect(good)


def test_graph_contact_route_checks_student_ownership():
    with pytest.raises(HTTPException) as exc:
        graph.contact_route("student-2", "company-1", {"rol": "ESTUDIANTE", "estudiante_id": "student-1"})
    assert exc.value.status_code == 403


def test_recommendations_require_active_student_and_report_dependency_failure():
    user = {"rol": "ESTUDIANTE", "estudiante_id": "student-1"}
    with patch("backend.services.graph.recommendations", return_value=[]) as recommend:
        assert graph.recommendations("student-1", user) == []
        recommend.assert_called_once_with("student-1")
    with patch("backend.services.graph.recommendations", side_effect=RuntimeError("database detail")):
        with pytest.raises(HTTPException) as exc:
            graph.recommendations("student-1", user)
    assert exc.value.status_code == 503
    assert exc.value.detail == "recommendation data unavailable"


def test_recommendations_do_not_report_empty_when_graph_projection_is_missing():
    user = {"rol": "ESTUDIANTE", "estudiante_id": "student-1"}
    with patch("backend.services.graph.recommendations", side_effect=graph.graph_service.GraphUnavailable("recommendation graph unavailable")) as recommend:
        with pytest.raises(HTTPException) as exc:
            graph.recommendations("student-1", user)
    assert exc.value.status_code == 503
    assert exc.value.detail == "recommendation graph unavailable"
    recommend.assert_called_once_with("student-1")


def test_graph_contact_distinguishes_unavailable_from_confirmed_empty():
    user = {"rol": "ESTUDIANTE", "estudiante_id": "student-1"}
    with patch("backend.services.graph.contact_route", return_value={"nodos": [], "saltos": None, "existe": False}):
        absent = graph.contact_route("student-1", "company-1", user)
    assert absent["existe"] is False
    with patch("backend.services.graph.contact_route", side_effect=graph.graph_service.GraphUnavailable("contact graph unavailable")):
        with pytest.raises(HTTPException) as exc:
            graph.contact_route("student-1", "company-1", user)
    assert exc.value.status_code == 503
    assert exc.value.detail == "contact graph unavailable"


def test_graph_controller_has_no_database_or_repository_dependencies():
    assert not hasattr(graph, "neo4j_driver")
    assert not hasattr(graph, "G")
    assert not hasattr(graph, "get_estudiante")
    assert not hasattr(graph, "get_empresa")
    assert not hasattr(graph, "get_proyecto")


def test_health_reports_unknown_pending_count_when_postgres_is_down():
    with patch.object(health, "pg_conn", side_effect=RuntimeError("database password detail")), \
         patch.object(health, "mongo_db", side_effect=RuntimeError("offline")), \
         patch.object(health, "neo4j_driver", side_effect=RuntimeError("offline")), \
         patch.object(health, "pending_count", side_effect=RuntimeError("database password detail")):
        response = health.health()
    assert response.pending_outbox is None
    assert response.status == "degraded"
    assert response.postgres is False
