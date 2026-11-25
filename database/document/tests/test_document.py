from __future__ import annotations

import uuid

import pytest
from pymongo.errors import DuplicateKeyError, WriteError

CARRERA_AMB = "10000000-0000-4000-8000-000000000101"
EMPRESA_HORIZONTE = "10000000-0000-4000-8000-000000000401"
ASESOR_ACADEMICO = "10000000-0000-4000-8000-000000000301"


def new_id() -> str:
    return str(uuid.uuid4())


def valid_expediente(pg_id: str) -> dict:
    return {
        "schema_version": 1,
        "pg_id": pg_id,
        "reportes": [
            {
                "id_reporte": "reporte-test-1",
                "periodo": "2026-07",
                "contenido": {"resumen": "Reporte de prueba"},
                "evaluaciones": [
                    {
                        "id_evaluacion": "evaluacion-test-1",
                        "asesor_id": ASESOR_ACADEMICO,
                        "rubrica_ref": {
                            "empresa_id": EMPRESA_HORIZONTE,
                            "carrera_id": CARRERA_AMB,
                            "version_rubrica": 1,
                        },
                        "respuestas": [
                            {"codigo_criterio": "metodo_ambiental", "valor": "Adecuado"},
                            {"codigo_criterio": "seguridad_campo", "valor": True},
                        ],
                    }
                ],
            }
        ],
    }


def test_expediente_valido_aceptado(mongo_db):
    pg_id = new_id()
    try:
        result = mongo_db.expediente.insert_one(valid_expediente(pg_id))
        assert result.inserted_id is not None
        stored = mongo_db.expediente.find_one({"pg_id": pg_id})
        assert stored["reportes"][0]["evaluaciones"][0]["respuestas"][1]["valor"] is True
    finally:
        mongo_db.expediente.delete_many({"pg_id": pg_id})


def test_documento_sin_valor_rechazado(mongo_db):
    pg_id = new_id()
    doc = valid_expediente(pg_id)
    del doc["reportes"][0]["evaluaciones"][0]["respuestas"][0]["valor"]
    try:
        with pytest.raises(WriteError) as exc:
            mongo_db.expediente.insert_one(doc)
        assert exc.value.code == 121
    finally:
        mongo_db.expediente.delete_many({"pg_id": pg_id})


def test_periodo_invalido_rechazado(mongo_db):
    pg_id = new_id()
    doc = valid_expediente(pg_id)
    doc["reportes"][0]["periodo"] = "2026-13"
    try:
        with pytest.raises(WriteError) as exc:
            mongo_db.expediente.insert_one(doc)
        assert exc.value.code == 121
    finally:
        mongo_db.expediente.delete_many({"pg_id": pg_id})


def test_campo_extra_rechazado(mongo_db):
    pg_id = new_id()
    doc = valid_expediente(pg_id)
    doc["campo_no_permitido"] = "x"
    try:
        with pytest.raises(WriteError) as exc:
            mongo_db.expediente.insert_one(doc)
        assert exc.value.code == 121
    finally:
        mongo_db.expediente.delete_many({"pg_id": pg_id})


def test_schema_version_debe_ser_int(mongo_db):
    pg_id = new_id()
    doc = valid_expediente(pg_id)
    doc["schema_version"] = 1.0
    try:
        with pytest.raises(WriteError) as exc:
            mongo_db.expediente.insert_one(doc)
        assert exc.value.code == 121
    finally:
        mongo_db.expediente.delete_many({"pg_id": pg_id})


def test_pg_id_duplicado_rechazado(mongo_db):
    pg_id = new_id()
    try:
        mongo_db.expediente.insert_one(valid_expediente(pg_id))
        with pytest.raises(DuplicateKeyError) as exc:
            mongo_db.expediente.insert_one(valid_expediente(pg_id))
        assert exc.value.code == 11000
    finally:
        mongo_db.expediente.delete_many({"pg_id": pg_id})


def test_actualizacion_anidada_de_respuesta(mongo_db):
    pg_id = new_id()
    try:
        mongo_db.expediente.insert_one(valid_expediente(pg_id))
        result = mongo_db.expediente.update_one(
            {
                "pg_id": pg_id,
                "reportes.id_reporte": "reporte-test-1",
                "reportes.evaluaciones.id_evaluacion": "evaluacion-test-1",
            },
            {
                "$set": {
                    "reportes.$[r].evaluaciones.$[e].respuestas.$[x].valor": "Ajustado"
                }
            },
            array_filters=[
                {"r.id_reporte": "reporte-test-1"},
                {"e.id_evaluacion": "evaluacion-test-1"},
                {"x.codigo_criterio": "metodo_ambiental"},
            ],
        )
        assert result.modified_count == 1
        stored = mongo_db.expediente.find_one({"pg_id": pg_id})
        respuestas = stored["reportes"][0]["evaluaciones"][0]["respuestas"]
        valores = {item["codigo_criterio"]: item["valor"] for item in respuestas}
        assert valores["metodo_ambiental"] == "Ajustado"
        assert valores["seguridad_campo"] is True
    finally:
        mongo_db.expediente.delete_many({"pg_id": pg_id})


def test_catalogo_rubrica_valido(mongo_db):
    pg_id = new_id()
    doc = {
        "schema_version": 1,
        "pg_id": pg_id,
        "versiones": [
            {
                "carrera_id": CARRERA_AMB,
                "version_rubrica": 1,
                "criterios": [
                    {
                        "codigo_criterio": "calidad_datos",
                        "nombre": "Calidad de datos",
                        "tipo_respuesta": "numero",
                        "obligatorio": True,
                    }
                ],
            }
        ],
    }
    try:
        mongo_db.catalogo_rubricas.insert_one(doc)
        stored = mongo_db.catalogo_rubricas.find_one({"pg_id": pg_id})
        assert stored["versiones"][0]["criterios"][0]["tipo_respuesta"] == "numero"
    finally:
        mongo_db.catalogo_rubricas.delete_many({"pg_id": pg_id})


def test_catalogo_tipo_respuesta_invalido(mongo_db):
    pg_id = new_id()
    doc = {
        "schema_version": 1,
        "pg_id": pg_id,
        "versiones": [
            {
                "carrera_id": CARRERA_AMB,
                "version_rubrica": 1,
                "criterios": [
                    {
                        "codigo_criterio": "escala",
                        "nombre": "Escala no permitida",
                        "tipo_respuesta": "escala",
                    }
                ],
            }
        ],
    }
    try:
        with pytest.raises(WriteError) as exc:
            mongo_db.catalogo_rubricas.insert_one(doc)
        assert exc.value.code == 121
    finally:
        mongo_db.catalogo_rubricas.delete_many({"pg_id": pg_id})
