# F4 — Evidencia de MongoDB

25 de noviembre de 2026 · MongoDB 8.0.38 · base `redresidencias`.

## Inspección de colecciones, validadores e índices

Comando:

```powershell
$env:PYTHONUTF8='1'
.\.venv\Scripts\python.exe scripts\inspect_databases.py
```

Salida observada (fragmento MongoDB, código 0):

```text
== MongoDB ==
colecciones: catalogo_rubricas, expediente
expediente: documentos=2 validationAction=error validationLevel=strict indexes=_id_, ux_expediente_pg_id
catalogo_rubricas: documentos=2 validationAction=error validationLevel=strict indexes=_id_, ux_catalogo_rubricas_pg_id
expediente 0701:
{
  "pg_id": "10000000-0000-4000-8000-000000000701",
  "reportes": [
    {
      "id_reporte": "reporte-lucia-2026-05",
      "periodo": "2026-05",
      "contenido": {
        "resumen": "Avance de seguimiento de manantiales en la cuenca alta.",
        "horas": 48
      },
      "evaluaciones": [
        {
          "id_evaluacion": "evaluacion-lucia-2026-05",
          "asesor_id": "10000000-0000-4000-8000-000000000301",
          "rubrica_ref": {
            "empresa_id": "10000000-0000-4000-8000-000000000401",
            "carrera_id": "10000000-0000-4000-8000-000000000101",
            "version_rubrica": 1
          },
          "respuestas": [
            {
              "codigo_criterio": "metodo_ambiental",
              "valor": "Método pertinente para el sitio y replicable."
            },
            {
              "codigo_criterio": "seguridad_campo",
              "valor": true
            }
          ]
        }
      ]
    }
  ],
  "schema_version": 1
}
```

## Validación estricta ejecutada

Comando:

```powershell
.\.venv\Scripts\python.exe -m pytest database\document\tests -v
```

Salida (código 0):

```text
database/document/tests/test_document.py::test_expediente_valido_aceptado PASSED [ 11%]
database/document/tests/test_document.py::test_documento_sin_valor_rechazado PASSED [ 22%]
database/document/tests/test_document.py::test_periodo_invalido_rechazado PASSED [ 33%]
database/document/tests/test_document.py::test_campo_extra_rechazado PASSED [ 44%]
database/document/tests/test_document.py::test_schema_version_debe_ser_int PASSED [ 55%]
database/document/tests/test_document.py::test_pg_id_duplicado_rechazado PASSED [ 66%]
database/document/tests/test_document.py::test_actualizacion_anidada_de_respuesta PASSED [ 77%]
database/document/tests/test_document.py::test_catalogo_rubrica_valido PASSED [ 88%]
database/document/tests/test_document.py::test_catalogo_tipo_respuesta_invalido PASSED [100%]

============================== 9 passed in 0.34s ==============================
```

## Rechazo directo de un documento inválido

Se intentó insertar un expediente con `periodo = "2026-13"` y `pg_id` inexistente. El validador `$jsonSchema` lo rechazó antes de almacenarlo:

```text
INVALIDO RECHAZADO code= 121
DETALLE: Document failed validation
```

El código 121 es `DocumentValidationFailure` de MongoDB. El documento no se almacena porque la validación ocurre antes de la escritura.

## Qué demuestra esta salida

- Ambas colecciones tienen `validationAction: error` y `validationLevel: strict`: no se aceptan documentos fuera de esquema ni siquiera en actualizaciones.
- `additionalProperties: false` bloquea campos no modelados; las pruebas lo confirman con `test_campo_extra_rechazado`.
- `schema_version` exige entero (`int`), no `double`: `test_schema_version_debe_ser_int`.
- El periodo debe cumplir `YYYY-MM` con mes 01–12.
- `ux_expediente_pg_id` y `ux_catalogo_rubricas_pg_id` impiden duplicar la referencia canónica de PostgreSQL.
- La actualización anidada con `arrayFilters` modifica una respuesta sin alterar las demás, lo que habilita edición de evaluaciones en F6.
- Cada `pg_id` documental apunta a una asignación o empresa existente, verificado por `check_consistency.py` y por `test_coherence.py`.

**Resultado:** el modelo documental está impuesto por el motor, no solo por la aplicación, y los documentos sembrados respetan la referencia canónica.
