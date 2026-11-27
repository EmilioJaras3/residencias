from __future__ import annotations

from unittest.mock import patch, MagicMock

import pytest


def test_authenticate_unknown_user():
    with patch("backend.services.auth.get_cuenta_by_login", return_value=None):
        from backend.services.auth import authenticate
        assert authenticate("nope", "x") is None


def test_authenticate_wrong_password():
    fake = {"id": "1", "identificador_login": "u", "password_hash": "h", "rol": "ESTUDIANTE",
            "estudiante_id": None, "asesor_id": None, "activa": True}
    with patch("backend.services.auth.get_cuenta_by_login", return_value=fake), \
         patch("backend.services.auth.verify_password", return_value=False):
        from backend.services.auth import authenticate
        assert authenticate("u", "x") is None


def test_authenticate_inactive_account():
    fake = {"id": "1", "identificador_login": "u", "password_hash": "h", "rol": "ESTUDIANTE",
            "estudiante_id": None, "asesor_id": None, "activa": False}
    with patch("backend.services.auth.get_cuenta_by_login", return_value=fake):
        from backend.services.auth import authenticate
        assert authenticate("u", "x") is None


def test_authenticate_success():
    fake = {"id": "1", "identificador_login": "u", "password_hash": "h", "rol": "ESTUDIANTE",
            "estudiante_id": None, "asesor_id": None, "activa": True}
    with patch("backend.services.auth.get_cuenta_by_login", return_value=fake), \
         patch("backend.services.auth.verify_password", return_value=True):
        from backend.services.auth import authenticate
        assert authenticate("u", "pass") == fake


def test_login_returns_token_and_csrf():
    fake = {"id": "1", "identificador_login": "u", "password_hash": "h", "rol": "COORDINACION",
            "estudiante_id": None, "asesor_id": None, "activa": True}
    with patch("backend.services.auth.authenticate", return_value=fake), \
         patch("backend.services.auth.create_session"), \
         patch("backend.services.auth.new_session_token", return_value="tok123"), \
         patch("backend.services.auth.digest_token", return_value=b"digest"), \
         patch("backend.services.auth.session_expiry"), \
         patch("backend.services.auth.new_csrf_token", return_value="csrf456"):
        from backend.services.auth import login
        result = login("u", "pass")
        assert result is not None
        token, csrf, user = result
        assert token == "tok123"
        assert csrf == "csrf456"
        assert user["rol"] == "COORDINACION"


def test_login_failure_returns_none():
    with patch("backend.services.auth.authenticate", return_value=None):
        from backend.services.auth import login
        assert login("u", "wrong") is None


def test_diff_ok_when_all_aligned():
    with patch("backend.services.outbox.rel_repo.list_proyectos", return_value=[{"empresa_id": "E1", "id": "P1"}]), \
         patch("backend.services.outbox.graph_repo.all_ofertas", return_value={("E1", "P1")}), \
         patch("backend.services.outbox.rel_repo.list_asignaciones", return_value=[]), \
         patch("backend.services.outbox.doc_repo.all_expediente_pg_ids", return_value=set()), \
         patch("backend.services.outbox.doc_repo.all_rubrica_refs", return_value=set()), \
         patch("backend.services.outbox.doc_repo.list_expedientes", return_value=[]):
        from backend.services.outbox import diff
        result = diff()
        assert result["ok"] is True
        assert result["missing_in_derived"] == []
        assert result["extra_in_derived"] == []


def test_diff_detects_missing_edge():
    with patch("backend.services.outbox.rel_repo.list_proyectos", return_value=[{"empresa_id": "E1", "id": "P1"}]), \
         patch("backend.services.outbox.graph_repo.all_ofertas", return_value=set()), \
         patch("backend.services.outbox.rel_repo.list_asignaciones", return_value=[]), \
         patch("backend.services.outbox.doc_repo.all_expediente_pg_ids", return_value=set()), \
         patch("backend.services.outbox.doc_repo.all_rubrica_refs", return_value=set()), \
         patch("backend.services.outbox.doc_repo.list_expedientes", return_value=[]):
        from backend.services.outbox import diff
        result = diff()
        assert result["ok"] is False
        assert any(d["source"] == "neo4j" for d in result["missing_in_derived"])


def test_diff_detects_missing_expediente():
    with patch("backend.services.outbox.rel_repo.list_proyectos", return_value=[]), \
         patch("backend.services.outbox.graph_repo.all_ofertas", return_value=set()), \
         patch("backend.services.outbox.rel_repo.list_asignaciones", return_value=[{"id": "A1"}]), \
         patch("backend.services.outbox.doc_repo.all_expediente_pg_ids", return_value=set()), \
         patch("backend.services.outbox.doc_repo.all_rubrica_refs", return_value=set()), \
         patch("backend.services.outbox.doc_repo.list_expedientes", return_value=[]):
        from backend.services.outbox import diff
        result = diff()
        assert result["ok"] is False
        assert any(d["entity"] == "expediente" for d in result["missing_in_derived"])


def test_diff_detects_orphan_expediente():
    with patch("backend.services.outbox.rel_repo.list_proyectos", return_value=[]), \
         patch("backend.services.outbox.graph_repo.all_ofertas", return_value=set()), \
         patch("backend.services.outbox.rel_repo.list_asignaciones", return_value=[]), \
         patch("backend.services.outbox.doc_repo.all_expediente_pg_ids", return_value={"ORPHAN1"}), \
         patch("backend.services.outbox.doc_repo.all_rubrica_refs", return_value=set()), \
         patch("backend.services.outbox.doc_repo.list_expedientes", return_value=[]):
        from backend.services.outbox import diff
        result = diff()
        assert result["ok"] is False
        assert any(d["issue"] == "expediente huérfano" for d in result["extra_in_derived"])


def test_diff_handles_neo4j_unavailable():
    with patch("backend.services.outbox.rel_repo.list_proyectos", return_value=[]), \
         patch("backend.services.outbox.graph_repo.all_ofertas", side_effect=RuntimeError("down")), \
         patch("backend.services.outbox.rel_repo.list_asignaciones", return_value=[]), \
         patch("backend.services.outbox.doc_repo.all_expediente_pg_ids", return_value=set()), \
         patch("backend.services.outbox.doc_repo.all_rubrica_refs", return_value=set()), \
         patch("backend.services.outbox.doc_repo.list_expedientes", return_value=[]):
        from backend.services.outbox import diff
        result = diff()
        assert result["neo4j_available"] is False
        assert result["ok"] is False


def test_diff_handles_mongo_unavailable():
    with patch("backend.services.outbox.rel_repo.list_proyectos", return_value=[]), \
         patch("backend.services.outbox.graph_repo.all_ofertas", return_value=set()), \
         patch("backend.services.outbox.rel_repo.list_asignaciones", return_value=[]), \
         patch("backend.services.outbox.doc_repo.all_expediente_pg_ids", side_effect=RuntimeError("down")), \
         patch("backend.services.outbox.doc_repo.all_rubrica_refs", return_value=set()), \
         patch("backend.services.outbox.doc_repo.list_expedientes", return_value=[]):
        from backend.services.outbox import diff
        result = diff()
        assert result["mongo_available"] is False
        assert result["ok"] is False
