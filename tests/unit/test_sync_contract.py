from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest
from backend.models import AssignmentCreate


def test_project_mutation_enqueues_event_before_same_connection_commit():
    conn = MagicMock()
    cursor = conn.cursor.return_value.__enter__.return_value
    with patch("backend.repositories.relational.pg_conn", return_value=conn), \
         patch("backend.repositories.relational.new_uuid", return_value="P1"), \
         patch("backend.repositories.relational._insert_outbox_event") as insert_event:
        from backend.repositories.relational import create_proyecto

        result = create_proyecto("Project", "RESIDENCIA", 1, "E1", "ABIERTO")

    assert result["id"] == "P1"
    assert insert_event.call_args.args[0] is cursor
    conn.commit.assert_called_once_with()


def test_project_mutation_rolls_back_entity_when_event_insert_fails():
    conn = MagicMock()
    with patch("backend.repositories.relational.pg_conn", return_value=conn), \
         patch("backend.repositories.relational.new_uuid", return_value="P1"), \
         patch("backend.repositories.relational._insert_outbox_event", side_effect=RuntimeError("event failed")):
        from backend.repositories.relational import create_proyecto

        with pytest.raises(RuntimeError, match="event failed"):
            create_proyecto("Project", "RESIDENCIA", 1, "E1", "ABIERTO")

    conn.rollback.assert_called_once_with()
    conn.commit.assert_not_called()


def test_assignment_creation_enqueues_on_same_connection_before_commit():
    conn = MagicMock()
    cursor = conn.cursor.return_value.__enter__.return_value
    cursor.fetchone.return_value = ("A1",)
    with patch("backend.repositories.relational.pg_conn", return_value=conn), \
         patch("backend.repositories.relational._insert_outbox_event") as insert_event:
        from backend.repositories.relational import create_asignacion

        result = create_asignacion("S1", "P1", "AA1", None)

    assert result == "A1"
    assert insert_event.call_args.args[0] is cursor
    conn.commit.assert_called_once_with()


def test_assignment_creation_rolls_back_when_outbox_insert_fails():
    conn = MagicMock()
    conn.cursor.return_value.__enter__.return_value.fetchone.return_value = ("A1",)
    with patch("backend.repositories.relational.pg_conn", return_value=conn), \
         patch("backend.repositories.relational._insert_outbox_event", side_effect=RuntimeError("event failed")):
        from backend.repositories.relational import create_asignacion

        with pytest.raises(RuntimeError, match="event failed"):
            create_asignacion("S1", "P1", "AA1", None)

    conn.rollback.assert_called_once_with()
    conn.commit.assert_not_called()


def test_dispatcher_claims_legacy_processing_rows_with_skip_locked():
    conn = MagicMock()
    cursor = conn.cursor.return_value.__enter__.return_value
    cursor.fetchone.return_value = None
    with patch("backend.services.outbox.pg_conn", return_value=conn):
        from backend.services.outbox import run_dispatcher

        result = run_dispatcher(limit=7)

    claim_sql = cursor.execute.call_args.args[0].upper()
    assert "FOR UPDATE SKIP LOCKED" in claim_sql
    assert "PROCESSING" in claim_sql
    assert result["considered"] == 0


def test_dispatcher_applies_event_before_committing_processed_status():
    conn = MagicMock()
    cursor = conn.cursor.return_value.__enter__.return_value
    cursor.description = [SimpleNamespace(name=name) for name in ("id", "event_type", "aggregate_type", "aggregate_id", "payload", "attempts")]
    cursor.fetchone.side_effect = [("E1", "asignacion.eliminada", "asignacion", "A1", {}, 0), None]
    with patch("backend.services.outbox.pg_conn", return_value=conn), \
         patch("backend.services.outbox._apply_event") as apply:
        from backend.services.outbox import run_dispatcher

        result = run_dispatcher(limit=1)

    apply.assert_called_once_with({"id": "E1", "event_type": "asignacion.eliminada", "aggregate_type": "asignacion", "aggregate_id": "A1", "payload": {}, "attempts": 0})
    assert result == {"processed": 1, "failed": 0, "considered": 1}
    conn.commit.assert_called_once_with()


def test_dispatcher_schedules_failure_without_persisting_server_text():
    conn = MagicMock()
    cursor = conn.cursor.return_value.__enter__.return_value
    cursor.description = [SimpleNamespace(name=name) for name in ("id", "event_type", "aggregate_type", "aggregate_id", "payload", "attempts")]
    cursor.fetchone.side_effect = [("E1", "asignacion.eliminada", "asignacion", "A1", {}, 0), None]
    with patch("backend.services.outbox.pg_conn", return_value=conn), \
         patch("backend.services.outbox._apply_event", side_effect=RuntimeError("sensitive server detail")):
        from backend.services.outbox import run_dispatcher

        result = run_dispatcher(limit=1)

    failure_update = next(call for call in cursor.execute.call_args_list if "UPDATE OUTBOX_EVENTS" in call.args[0].upper())
    assert "interval '1 second'" in failure_update.args[0]
    assert "sensitive server detail" not in failure_update.args[1][0]
    assert result == {"processed": 0, "failed": 1, "considered": 1}


def test_assignment_creation_is_coordination_only():
    from backend.controllers.assignments import create_assignment

    with patch("backend.controllers.assignments.create_asignacion") as create:
        with pytest.raises(Exception) as exc:
            create_assignment(
                AssignmentCreate(estudiante_id="S1", proyecto_id="P1", asesor_academico_id="A1"),
                {"rol": "ASESOR", "asesor_id": "A1"},
            )

    assert getattr(exc.value, "status_code", None) == 403
    create.assert_not_called()


def test_assignment_reads_are_scoped_to_current_advisor():
    from backend.controllers.assignments import get_assignment

    assignment = {"id": "AS1", "estudiante_id": "S1", "asesor_academico_id": "A1", "asesor_empresa_id": "A2"}
    with patch("backend.controllers.assignments.get_asignacion", return_value=assignment):
        with pytest.raises(Exception) as exc:
            get_assignment("AS1", {"rol": "ASESOR", "asesor_id": "A3"})

    assert getattr(exc.value, "status_code", None) == 403


def test_project_deletion_does_not_detach_native_graph_relationships():
    from backend.repositories import graph

    driver = MagicMock()
    session = driver.session.return_value.__enter__.return_value
    tx = MagicMock()
    session.execute_write.side_effect = lambda callback: callback(tx)
    with patch("backend.repositories.graph.neo4j_driver", return_value=driver):
        graph.delete_entity_node("P1")

    drop_edge, prune = tx.run.call_args_list
    assert "OFRECE_PROYECTO" in drop_edge.args[0]
    assert "NOT EXISTS" in prune.args[0]
    assert "keys(p)" in prune.args[0]
    assert "DETACH DELETE" not in (drop_edge.args[0] + prune.args[0]).upper()
    assert drop_edge.kwargs == prune.kwargs == {"id": "P1"}


def test_reconcile_reports_unavailable_engines_without_claiming_repair():
    with patch("backend.services.outbox.diff", return_value={"missing_in_derived": [{"source": "mongo", "entity": "engine"}], "extra_in_derived": [], "mongo_available": False, "neo4j_available": False}), \
         patch("backend.services.outbox.rel_repo.list_proyectos", return_value=[]), \
         patch("backend.services.outbox.rel_repo.list_asignaciones", return_value=[]), \
         patch("backend.services.outbox.graph_repo.all_ofertas", side_effect=RuntimeError("down")), \
         patch("backend.services.outbox.doc_repo.all_expediente_pg_ids", side_effect=RuntimeError("down")):
        from backend.services.outbox import reconcile

        result = reconcile()

    assert result["repaired"] == 0
    assert result["diff_after"]["mongo_available"] is False
def test_dispatch_normalizes_postgres_uuid_before_matching_neo4j():
    from uuid import UUID

    project_id = UUID("00000000-0000-0000-0000-000000000001")
    with patch("backend.services.outbox.graph_repo.delete_entity_node") as remove_projection:
        from backend.services.outbox import _apply_event

        _apply_event({"event_type": "proyecto.eliminado", "aggregate_id": project_id, "payload": {}})

    remove_projection.assert_called_once_with(str(project_id))
