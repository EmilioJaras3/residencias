from __future__ import annotations

from unittest.mock import patch

import pytest
from fastapi import HTTPException

from backend.controllers.students import get_student, list_students


def test_student_list_passes_student_identity_to_repository_scope():
    user = {"rol": "ESTUDIANTE", "estudiante_id": "student-1"}
    with patch("backend.controllers.students.list_estudiantes", return_value=[]) as list_records:
        assert list_students(carrera_id="career-1", limit=10, offset=5, user=user) == []

    list_records.assert_called_once_with(
        "career-1", None, 10, 5, rol="ESTUDIANTE", estudiante_id="student-1", asesor_id=None
    )


def test_student_detail_uses_scoped_repository_lookup_without_existence_leak():
    user = {"rol": "ESTUDIANTE", "estudiante_id": "student-1"}
    with patch("backend.controllers.students.get_estudiante", return_value=None) as get_record:
        with pytest.raises(HTTPException) as exc:
            get_student("student-2", user=user)

    assert exc.value.status_code == 404
    get_record.assert_called_once_with(
        "student-2", rol="ESTUDIANTE", estudiante_id="student-1", asesor_id=None
    )


def test_student_endpoints_reject_missing_role_or_identity():
    with pytest.raises(HTTPException) as missing_role:
        list_students(user={})
    with pytest.raises(HTTPException) as missing_identity:
        get_student("student-1", user={"rol": "ASESOR"})

    assert missing_role.value.status_code == 403
    assert missing_identity.value.status_code == 403


def test_coordination_keeps_existing_inventory_filters():
    user = {"rol": "COORDINACION"}
    with patch("backend.controllers.students.list_estudiantes", return_value=[]) as list_records:
        assert list_students(carrera_id="career-1", estado="ACTIVO", limit=9, offset=2, user=user) == []

    list_records.assert_called_once_with(
        "career-1", "ACTIVO", 9, 2, rol="COORDINACION", estudiante_id=None, asesor_id=None
    )


def test_student_repository_scope_is_applied_before_filters_and_pagination():
    from backend.repositories import relational

    with patch.object(relational, "fetch_all", return_value=[]) as fetch:
        relational.list_estudiantes(
            "career-1", "ACTIVO", 7, 4, rol="ESTUDIANTE", estudiante_id="student-1"
        )

    query, params = fetch.call_args.args
    assert "WHERE TRUE AND id=%s AND carrera_id=%s AND estado=%s" in query
    assert query.endswith("LIMIT %s OFFSET %s")
    assert params == ["student-1", "career-1", "ACTIVO", 7, 4]


def test_advisor_student_scope_uses_current_academic_or_enterprise_assignment():
    from backend.repositories import relational

    with patch.object(relational, "fetch_all", return_value=[]) as fetch:
        relational.list_estudiantes(
            "career-1", "ACTIVO", 7, 4, rol="ASESOR", asesor_id="advisor-1"
        )

    query, params = fetch.call_args.args
    assert "EXISTS" in query
    assert "a.estado='ACTIVA'" in query
    assert "a.asesor_academico_id=%s OR a.asesor_empresa_id=%s" in query
    assert query.index("EXISTS") < query.index("carrera_id=%s") < query.index("estado=%s")
    assert query.endswith("LIMIT %s OFFSET %s")
    assert params == ["advisor-1", "advisor-1", "career-1", "ACTIVO", 7, 4]


def test_advisor_detail_reuses_the_same_current_assignment_scope():
    from backend.repositories import relational

    with patch.object(relational, "fetch_one", return_value=None) as fetch:
        result = relational.get_estudiante("student-1", rol="ASESOR", asesor_id="advisor-1")

    assert result is None
    query, params = fetch.call_args.args
    assert "EXISTS" in query
    assert "a.estado='ACTIVA'" in query
    assert "a.asesor_academico_id=%s OR a.asesor_empresa_id=%s" in query
    assert "WHERE id=%s AND EXISTS (" in query
    assert params == ("student-1", "advisor-1", "advisor-1")


def test_unscoped_repository_calls_keep_their_legacy_query_shape():
    from backend.repositories import relational

    with patch.object(relational, "fetch_all", return_value=[]) as fetch_all, \
         patch.object(relational, "fetch_one", return_value=None) as fetch_one:
        relational.list_estudiantes("career-1", "ACTIVO", 7, 4)
        relational.get_estudiante("student-1")

    assert fetch_all.call_args.args == (
        "SELECT id, matricula, nombre, carrera_id, estado FROM estudiante WHERE TRUE AND carrera_id=%s AND estado=%s ORDER BY matricula LIMIT %s OFFSET %s",
        ["career-1", "ACTIVO", 7, 4],
    )
    assert fetch_one.call_args.args == (
        "SELECT id, matricula, nombre, carrera_id, estado FROM estudiante WHERE id=%s",
        ("student-1",),
    )
