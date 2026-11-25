from __future__ import annotations

from unittest.mock import patch

import pytest


def test_authenticate_unknown_user():
    with patch("backend.app.services.auth.get_cuenta_by_login", return_value=None):
        from backend.app.services.auth import authenticate

        assert authenticate("nope", "x") is None


def test_authenticate_wrong_password():
    fake = {
        "id": "1",
        "identificador_login": "u",
        "password_hash": "argon2$wrong",
        "rol": "ESTUDIANTE",
        "estudiante_id": None,
        "asesor_id": None,
        "activa": True,
    }
    with patch("backend.app.services.auth.get_cuenta_by_login", return_value=fake), \
         patch("backend.app.services.auth.verify_password", return_value=False):
        from backend.app.services.auth import authenticate

        assert authenticate("u", "x") is None


def test_authenticate_inactive_account():
    fake = {
        "id": "1",
        "identificador_login": "u",
        "password_hash": "h",
        "rol": "ESTUDIANTE",
        "estudiante_id": None,
        "asesor_id": None,
        "activa": False,
    }
    with patch("backend.app.services.auth.get_cuenta_by_login", return_value=fake):
        from backend.app.services.auth import authenticate

        assert authenticate("u", "x") is None


def test_diff_ok_when_all_aligned():
    with patch("backend.app.services.outbox.rel_repo.list_proyectos", return_value=[
        {"empresa_id": "E1", "id": "P1"}
    ]), patch("backend.app.services.outbox.graph_repo.all_ofertas", return_value={("E1", "P1")}), \
         patch("backend.app.services.outbox.rel_repo.list_asignaciones", return_value=[]), \
         patch("backend.app.services.outbox.doc_repo.all_expediente_pg_ids", return_value=set()), \
         patch("backend.app.services.outbox.doc_repo.all_rubrica_refs", return_value=set()), \
         patch("backend.app.services.outbox.doc_repo.list_expedientes", return_value=[]):
        from backend.app.services.outbox import diff

        result = diff()
        assert result["ok"] is True
        assert result["missing_in_derived"] == []
        assert result["extra_in_derived"] == []


def test_diff_detects_missing_edge():
    with patch("backend.app.services.outbox.rel_repo.list_proyectos", return_value=[
        {"empresa_id": "E1", "id": "P1"}
    ]), patch("backend.app.services.outbox.graph_repo.all_ofertas", return_value=set()), \
         patch("backend.app.services.outbox.rel_repo.list_asignaciones", return_value=[]), \
         patch("backend.app.services.outbox.doc_repo.all_expediente_pg_ids", return_value=set()), \
         patch("backend.app.services.outbox.doc_repo.all_rubrica_refs", return_value=set()), \
         patch("backend.app.services.outbox.doc_repo.list_expedientes", return_value=[]):
        from backend.app.services.outbox import diff

        result = diff()
        assert result["ok"] is False
        assert any(d["source"] == "neo4j" for d in result["missing_in_derived"])


def test_diff_handles_neo4j_unavailable():
    with patch("backend.app.services.outbox.rel_repo.list_proyectos", return_value=[]), \
         patch("backend.app.services.outbox.graph_repo.all_ofertas", side_effect=RuntimeError("down")), \
         patch("backend.app.services.outbox.rel_repo.list_asignaciones", return_value=[]), \
         patch("backend.app.services.outbox.doc_repo.all_expediente_pg_ids", return_value=set()), \
         patch("backend.app.services.outbox.doc_repo.all_rubrica_refs", return_value=set()), \
         patch("backend.app.services.outbox.doc_repo.list_expedientes", return_value=[]):
        from backend.app.services.outbox import diff

        result = diff()
        assert result["neo4j_available"] is False
        assert result["ok"] is False
