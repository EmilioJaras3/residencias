from __future__ import annotations

import threading
import uuid
from datetime import date

import psycopg
import pytest

from database.helpers import pg_kwargs

CARRERA_AMB = "10000000-0000-4000-8000-000000000101"
EMPRESA_HORIZONTE = "10000000-0000-4000-8000-000000000401"
EMPRESA_ANDINA = "10000000-0000-4000-8000-000000000402"
ASESOR_ACADEMICO = "10000000-0000-4000-8000-000000000301"
ASESOR_EMPRESARIAL_HORIZONTE = "10000000-0000-4000-8000-000000000302"
ASESOR_EMPRESARIAL_ANDINA = "10000000-0000-4000-8000-000000000303"
PROYECTO_MONITOREO = "10000000-0000-4000-8000-000000000502"
PROYECTO_CARTOGRAFIA = "10000000-0000-4000-8000-000000000503"
ESTUDIANTE_MATEO = "10000000-0000-4000-8000-000000000202"


def new_id() -> str:
    return str(uuid.uuid4())


def add_identity(cur, entity_id: str, tipo: str) -> None:
    cur.execute("INSERT INTO identidad (id, tipo) VALUES (%s, %s)", (entity_id, tipo))


def add_student(cur, entity_id: str, matricula: str, estado: str = "ACTIVO") -> None:
    add_identity(cur, entity_id, "ESTUDIANTE")
    cur.execute(
        "INSERT INTO estudiante (id, matricula, nombre, carrera_id, estado) "
        "VALUES (%s, %s, %s, %s, %s)",
        (entity_id, matricula, f"Estudiante {matricula}", CARRERA_AMB, estado),
    )


def add_project(cur, entity_id: str, cupo: int = 1, estado: str = "ABIERTO",
                empresa_id: str = EMPRESA_HORIZONTE) -> None:
    add_identity(cur, entity_id, "PROYECTO_RESIDENCIA")
    cur.execute(
        "INSERT INTO proyecto_residencia "
        "(id, nombre, modalidad, cupo, empresa_id, estado) "
        "VALUES (%s, %s, 'RESIDENCIA', %s, %s, %s)",
        (entity_id, f"Proyecto {entity_id[:8]}", cupo, empresa_id, estado),
    )


def test_fk_estudiante_carrera_inexistente(pg):
    student_id = new_id()
    with pg.cursor() as cur:
        add_identity(cur, student_id, "ESTUDIANTE")
        with pytest.raises(psycopg.errors.ForeignKeyViolation) as exc:
            cur.execute(
                "INSERT INTO estudiante (id, matricula, nombre, carrera_id, estado) "
                "VALUES (%s, %s, 'Sin carrera', %s, 'ACTIVO')",
                (student_id, f"T{uuid.uuid4().hex[:10]}", new_id()),
            )
    assert exc.value.sqlstate == "23503"


def test_unique_matricula(pg):
    student_id = new_id()
    with pg.cursor() as cur:
        add_identity(cur, student_id, "ESTUDIANTE")
        with pytest.raises(psycopg.errors.UniqueViolation) as exc:
            cur.execute(
                "INSERT INTO estudiante (id, matricula, nombre, carrera_id, estado) "
                "VALUES (%s, 'A2021001', 'Duplicada', %s, 'ACTIVO')",
                (student_id, CARRERA_AMB),
            )
    assert exc.value.sqlstate == "23505"


def test_check_cupo_positivo(pg):
    project_id = new_id()
    with pg.cursor() as cur:
        add_identity(cur, project_id, "PROYECTO_RESIDENCIA")
        with pytest.raises(psycopg.errors.CheckViolation) as exc:
            cur.execute(
                "INSERT INTO proyecto_residencia "
                "(id, nombre, modalidad, cupo, empresa_id, estado) "
                "VALUES (%s, 'Cupo cero', 'RESIDENCIA', 0, %s, 'ABIERTO')",
                (project_id, EMPRESA_HORIZONTE),
            )
    assert exc.value.sqlstate == "23514"


def test_check_asesor_academico_sin_empresa(pg):
    advisor_id = new_id()
    with pg.cursor() as cur:
        add_identity(cur, advisor_id, "ASESOR")
        with pytest.raises(psycopg.errors.CheckViolation) as exc:
            cur.execute(
                "INSERT INTO asesor (id, nombre, tipo_asesor, empresa_id) "
                "VALUES (%s, 'Académico con empresa', 'ACADEMICO', %s)",
                (advisor_id, EMPRESA_HORIZONTE),
            )
    assert exc.value.sqlstate == "23514"


def test_identidad_tipo_no_cruzado(pg):
    entity_id = new_id()
    with pg.cursor() as cur:
        add_identity(cur, entity_id, "ESTUDIANTE")
        with pytest.raises(psycopg.errors.ForeignKeyViolation) as exc:
            cur.execute(
                "INSERT INTO carrera (id, codigo, nombre) VALUES (%s, %s, 'Carrera inválida')",
                (entity_id, f"C{uuid.uuid4().hex[:8]}"),
            )
    assert exc.value.sqlstate == "23503"


def test_unicidad_parcial_asignacion_activa(pg):
    with pg.cursor() as cur:
        for index, project_id in enumerate((PROYECTO_MONITOREO, PROYECTO_CARTOGRAFIA)):
            assignment_id = new_id()
            add_identity(cur, assignment_id, "ASIGNACION")
            if index == 0:
                cur.execute(
                    "INSERT INTO asignacion "
                    "(id, estudiante_id, proyecto_id, asesor_academico_id, estado, fecha_asignacion) "
                    "VALUES (%s, %s, %s, %s, 'ACTIVA', %s)",
                    (assignment_id, ESTUDIANTE_MATEO, project_id, ASESOR_ACADEMICO, date.today()),
                )
            else:
                with pytest.raises(psycopg.errors.UniqueViolation) as exc:
                    cur.execute(
                        "INSERT INTO asignacion "
                        "(id, estudiante_id, proyecto_id, asesor_academico_id, estado, fecha_asignacion) "
                        "VALUES (%s, %s, %s, %s, 'ACTIVA', %s)",
                        (assignment_id, ESTUDIANTE_MATEO, project_id, ASESOR_ACADEMICO, date.today()),
                    )
                assert exc.value.sqlstate == "23505"


def test_cupo_agotado_en_funcion(pg):
    project_id = new_id()
    first_student = new_id()
    second_student = new_id()
    with pg.cursor() as cur:
        add_project(cur, project_id, cupo=1)
        add_student(cur, first_student, f"T{uuid.uuid4().hex[:10]}")
        add_student(cur, second_student, f"T{uuid.uuid4().hex[:10]}")

        cur.execute(
            "SELECT fn_crear_asignacion(%s, %s, %s, %s)",
            (first_student, project_id, ASESOR_ACADEMICO, ASESOR_EMPRESARIAL_HORIZONTE),
        )
        assert cur.fetchone()[0] is not None

        with pytest.raises(psycopg.Error) as exc:
            cur.execute(
                "SELECT fn_crear_asignacion(%s, %s, %s, %s)",
                (second_student, project_id, ASESOR_ACADEMICO, ASESOR_EMPRESARIAL_HORIZONTE),
            )
    assert exc.value.sqlstate == "RR001"


def test_proyecto_cerrado_rechaza_asignacion(pg):
    project_id = new_id()
    student_id = new_id()
    with pg.cursor() as cur:
        add_project(cur, project_id, cupo=2, estado="CERRADO")
        add_student(cur, student_id, f"T{uuid.uuid4().hex[:10]}")
        with pytest.raises(psycopg.Error) as exc:
            cur.execute(
                "SELECT fn_crear_asignacion(%s, %s, %s, %s)",
                (student_id, project_id, ASESOR_ACADEMICO, ASESOR_EMPRESARIAL_HORIZONTE),
            )
    assert exc.value.sqlstate == "RR003"


def test_estudiante_egresado_rechaza_asignacion(pg):
    project_id = new_id()
    student_id = new_id()
    with pg.cursor() as cur:
        add_project(cur, project_id, cupo=2)
        add_student(cur, student_id, f"T{uuid.uuid4().hex[:10]}", estado="EGRESADO")
        with pytest.raises(psycopg.Error) as exc:
            cur.execute(
                "SELECT fn_crear_asignacion(%s, %s, %s, %s)",
                (student_id, project_id, ASESOR_ACADEMICO, ASESOR_EMPRESARIAL_HORIZONTE),
            )
    assert exc.value.sqlstate == "RR004"


def test_asesor_empresarial_de_otra_empresa_rechazado(pg):
    project_id = new_id()
    student_id = new_id()
    with pg.cursor() as cur:
        add_project(cur, project_id, cupo=2, empresa_id=EMPRESA_HORIZONTE)
        add_student(cur, student_id, f"T{uuid.uuid4().hex[:10]}")
        with pytest.raises(psycopg.Error) as exc:
            cur.execute(
                "SELECT fn_crear_asignacion(%s, %s, %s, %s)",
                (student_id, project_id, ASESOR_ACADEMICO, ASESOR_EMPRESARIAL_ANDINA),
            )
    assert exc.value.sqlstate == "RR004"


def test_rollback_explicito_no_deja_asignacion(pg):
    assignment_id = new_id()
    with pg.cursor() as cur:
        add_identity(cur, assignment_id, "ASIGNACION")
        cur.execute(
            "INSERT INTO asignacion "
            "(id, estudiante_id, proyecto_id, asesor_academico_id, estado, fecha_asignacion) "
            "VALUES (%s, %s, %s, %s, 'ACTIVA', %s)",
            (assignment_id, ESTUDIANTE_MATEO, PROYECTO_MONITOREO, ASESOR_ACADEMICO, date.today()),
        )
        cur.execute(
            "SELECT count(*) FROM asignacion WHERE estudiante_id = %s AND estado = 'ACTIVA'",
            (ESTUDIANTE_MATEO,),
        )
        assert cur.fetchone()[0] == 1

    pg.rollback()

    with pg.cursor() as cur:
        cur.execute(
            "SELECT count(*) FROM asignacion WHERE estudiante_id = %s AND estado = 'ACTIVA'",
            (ESTUDIANTE_MATEO,),
        )
        assert cur.fetchone()[0] == 0


def test_outbox_pendiente_por_defecto(pg):
    event_id = new_id()
    aggregate_id = new_id()
    with pg.cursor() as cur:
        cur.execute(
            "INSERT INTO outbox_events "
            "(id, event_type, aggregate_type, aggregate_id, payload) "
            "VALUES (%s, 'asignacion.creada', 'asignacion', %s, %s::jsonb)",
            (event_id, aggregate_id, '{"test": true}'),
        )
        cur.execute(
            "SELECT status, attempts FROM outbox_events WHERE id = %s",
            (event_id,),
        )
        status, attempts = cur.fetchone()
    assert status == "pending"
    assert attempts == 0


def test_concurrencia_ultimo_cupo(pg_auto):
    project_id = new_id()
    first_student = new_id()
    second_student = new_id()
    created_assignments: list[str] = []

    try:
        with pg_auto.cursor() as cur:
            add_project(cur, project_id, cupo=1)
            add_student(cur, first_student, f"T{uuid.uuid4().hex[:10]}")
            add_student(cur, second_student, f"T{uuid.uuid4().hex[:10]}")

        barrier = threading.Barrier(2)
        results: list[tuple[str, str]] = []
        results_lock = threading.Lock()

        def worker(student_id: str) -> None:
            conn = psycopg.connect(**pg_kwargs())
            try:
                barrier.wait(timeout=10)
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT fn_crear_asignacion(%s, %s, %s, %s)",
                        (student_id, project_id, ASESOR_ACADEMICO, ASESOR_EMPRESARIAL_HORIZONTE),
                    )
                    value = str(cur.fetchone()[0])
                conn.commit()
                with results_lock:
                    results.append(("ok", value))
            except psycopg.Error as exc:
                conn.rollback()
                with results_lock:
                    results.append(("error", exc.sqlstate or "desconocido"))
            finally:
                conn.close()

        threads = [
            threading.Thread(target=worker, args=(first_student,)),
            threading.Thread(target=worker, args=(second_student,)),
        ]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(timeout=30)
            assert not thread.is_alive(), "Un hilo de concurrencia quedó bloqueado"

        successes = [item for item in results if item[0] == "ok"]
        failures = [item for item in results if item[0] == "error"]
        assert len(successes) == 1, results
        assert len(failures) == 1 and failures[0][1] == "RR001", results

        with pg_auto.cursor() as cur:
            cur.execute(
                "SELECT id FROM asignacion WHERE proyecto_id = %s AND estado = 'ACTIVA'",
                (project_id,),
            )
            created_assignments = [str(row[0]) for row in cur.fetchall()]
            assert len(created_assignments) == 1
    finally:
        with pg_auto.cursor() as cur:
            cur.execute("DELETE FROM asignacion WHERE proyecto_id = %s", (project_id,))
            for assignment_id in created_assignments:
                cur.execute("DELETE FROM identidad WHERE id = %s", (assignment_id,))
            cur.execute("DELETE FROM proyecto_residencia WHERE id = %s", (project_id,))
            cur.execute(
                "DELETE FROM estudiante WHERE id IN (%s, %s)",
                (first_student, second_student),
            )
            cur.execute(
                "DELETE FROM identidad WHERE id IN (%s, %s, %s)",
                (project_id, first_student, second_student),
            )
