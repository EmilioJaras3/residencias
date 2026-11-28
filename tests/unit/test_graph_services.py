from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from backend.services import graph
from backend.repositories import graph as graph_repository


def test_recommendations_skip_inactive_student_without_graph_reads():
    with patch("backend.repositories.relational.get_estudiante", return_value={"id": "s1", "estado": "EGRESADO"}), \
         patch("backend.repositories.graph.entity_present") as present, \
         patch("backend.repositories.graph.recommend_projects") as recommend:
        assert graph.recommendations("s1") == []
    present.assert_not_called()
    recommend.assert_not_called()


def test_recommendations_require_graph_projection_and_enrich_only_open_projects():
    active = {"id": "s1", "estado": "ACTIVO"}
    open_project = {"id": "p1", "estado": "ABIERTO"}
    with patch("backend.repositories.relational.get_estudiante", return_value=active), \
         patch("backend.repositories.graph.entity_present", return_value=True) as present, \
         patch("backend.repositories.graph.recommend_projects", return_value=[{"proyecto_id": "p1", "coincidencias": 1}, {"proyecto_id": "p2", "coincidencias": 2}]), \
         patch("backend.repositories.relational.get_proyecto", side_effect=[open_project, None]):
        result = graph.recommendations("s1")
    assert result == [{"proyecto_id": "p1", "coincidencias": 1, "proyecto": open_project}]
    present.assert_called_once_with("estudiante", "s1")


def test_recommendations_distinguish_missing_student_from_unavailable_data():
    with patch("backend.repositories.relational.get_estudiante", return_value=None):
        with pytest.raises(graph.GraphNotFound, match="student not found"):
            graph.recommendations("s1")
    with patch("backend.repositories.relational.get_estudiante", side_effect=RuntimeError("database detail")):
        with pytest.raises(graph.GraphUnavailable, match="recommendation data unavailable"):
            graph.recommendations("s1")


def test_contact_route_checks_both_entities_and_preserves_confirmed_empty_route():
    absent_route = {"nodos": [], "saltos": None, "existe": False}
    with patch("backend.repositories.relational.get_estudiante", return_value={"id": "s1"}), \
         patch("backend.repositories.relational.get_empresa", return_value={"id": "c1"}), \
         patch("backend.repositories.graph.entity_present", side_effect=[True, True]) as present, \
         patch("backend.repositories.graph.contact_route", return_value=absent_route):
        assert graph.contact_route("s1", "c1") == absent_route
    assert present.call_args_list[0].args == ("estudiante", "s1")
    assert present.call_args_list[1].args == ("empresa", "c1")


def test_contact_route_reports_missing_endpoint_and_unavailable_graph_separately():
    with patch("backend.repositories.relational.get_estudiante", return_value=None), \
         patch("backend.repositories.relational.get_empresa", return_value={"id": "c1"}):
        with pytest.raises(graph.GraphNotFound, match="contact endpoint not found"):
            graph.contact_route("s1", "c1")
    with patch("backend.repositories.relational.get_estudiante", return_value={"id": "s1"}), \
         patch("backend.repositories.relational.get_empresa", return_value={"id": "c1"}), \
         patch("backend.repositories.graph.entity_present", return_value=False):
        with pytest.raises(graph.GraphUnavailable, match="contact graph unavailable"):
            graph.contact_route("s1", "c1")


def test_graph_presence_uses_closed_labels_and_bound_entity_id():
    driver = MagicMock()
    session = driver.session.return_value.__enter__.return_value
    session.run.return_value.single.return_value = {"present": True}
    with patch("backend.repositories.graph.neo4j_driver", return_value=driver):
        assert graph_repository.entity_present("estudiante", "s1") is True
        with pytest.raises(ValueError, match="unsupported graph label"):
            graph_repository.entity_present("student) DETACH DELETE n //", "s1")
    query = session.run.call_args.args[0]
    params = session.run.call_args.kwargs
    assert "MATCH (n:estudiante {id: $id})" in query
    assert params == {"id": "s1"}
