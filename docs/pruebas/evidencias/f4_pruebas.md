# F4 — Evidencia de la suite de pruebas

25 de noviembre de 2026 · pytest 9.2.0 · Python 3.13.7 · motores vivos en Docker.

## Comando y resultado global

```powershell
$env:PYTHONUTF8='1'
.\.venv\Scripts\python.exe -m pytest database -v --tb=short
```

Salida (código 0):

```text
============================= test session starts =============================
platform win32 -- Python 3.13.7, pytest-9.2.0, pluggy-1.7.0
cachedir: .pytest_cache
rootdir: C:\Users\jaras\Downloads\horacio\redresidencias-upch
configfile: pytest.ini
plugins: anyio-4.16.0, cov-7.1.0
collecting ... collected 38 items

database/document/tests/test_document.py::test_expediente_valido_aceptado PASSED [  2%]
database/document/tests/test_document.py::test_documento_sin_valor_rechazado PASSED [  5%]
database/document/tests/test_document.py::test_periodo_invalido_rechazado PASSED [  7%]
database/document/tests/test_document.py::test_campo_extra_rechazado PASSED [ 10%]
database/document/tests/test_document.py::test_schema_version_debe_ser_int PASSED [ 13%]
database/document/tests/test_document.py::test_pg_id_duplicado_rechazado PASSED [ 15%]
database/document/tests/test_document.py::test_actualizacion_anidada_de_respuesta PASSED [ 18%]
database/document/tests/test_document.py::test_catalogo_rubrica_valido PASSED [ 21%]
database/document/tests/test_document.py::test_catalogo_tipo_respuesta_invalido PASSED [ 23%]
database/graph/tests/test_graph.py::test_duplicado_entidad_id_rechazado PASSED [ 26%]
database/graph/tests/test_graph.py::test_merge_idempotente_de_nodo_y_relacion PASSED [ 28%]
database/graph/tests/test_graph.py::test_conteos_de_semilla PASSED       [ 31%]
database/graph/tests/test_graph.py::test_sin_nodos_huerfanos PASSED      [ 34%]
database/graph/tests/test_graph.py::test_direcciones_de_relaciones PASSED [ 36%]
database/graph/tests/test_graph.py::test_recomendacion_g01 PASSED        [ 39%]
database/graph/tests/test_graph.py::test_ruta_contacto_g01 PASSED        [ 42%]
database/graph/tests/test_graph.py::test_crud_de_relacion_propia PASSED  [ 44%]
database/relational/tests/test_relational.py::test_fk_estudiante_carrera_inexistente PASSED [ 47%]
database/relational/tests/test_relational.py::test_unique_matricula PASSED [ 50%]
database/relational/tests/test_relational.py::test_check_cupo_positivo PASSED [ 52%]
database/relational/tests/test_relational.py::test_check_asesor_academico_sin_empresa PASSED [ 55%]
database/relational/tests/test_relational.py::test_identidad_tipo_no_cruzado PASSED [ 57%]
database/relational/tests/test_relational.py::test_unicidad_parcial_asignacion_activa PASSED [ 60%]
database/relational/tests/test_relational.py::test_cupo_agotado_en_funcion PASSED [ 63%]
database/relational/tests/test_relational.py::test_proyecto_cerrado_rechaza_asignacion PASSED [ 65%]
database/relational/tests/test_relational.py::test_estudiante_egresado_rechaza_asignacion PASSED [ 68%]
database/relational/tests/test_relational.py::test_asesor_empresarial_de_otra_empresa_rechazado PASSED [ 71%]
database/relational/tests/test_relational.py::test_rollback_explicito_no_deja_asignacion PASSED [ 73%]
database/relational/tests/test_relational.py::test_outbox_pendiente_por_defecto PASSED [ 76%]
database/relational/tests/test_relational.py::test_concurrencia_ultimo_cupo PASSED [ 78%]
database/tests/test_coherence.py::test_todo_pg_id_documental_existe_en_postgres PASSED [ 81%]
database/tests/test_coherence.py::test_referencias_documentales_resuelven_en_postgres PASSED [ 84%]
database/tests/test_coherence.py::test_rubrica_ref_apunta_a_version_existente PASSED [ 86%]
database/tests/test_coherence.py::test_cada_nodo_neo4j_es_identidad_postgres PASSED [ 89%]
database/tests/test_coherence.py::test_etiquetas_neo4j_corresponden_al_tipo_pg PASSED [ 92%]
database/tests/test_coherence.py::test_ofertas_neo4j_reflejan_empresa_de_proyecto_pg PASSED [ 94%]
database/tests/test_coherence.py::test_competencias_de_estudiantes_solo_para_estudiantes PASSED [ 97%]
database/tests/test_coherence.py::test_identidad_tipos_sin_duplicados PASSED [100%]

============================= 38 passed in 4.13s ==============================
```

## Distribución

| Módulo | Casos | Qué cubre |
|---|---:|---|
| `database/relational/tests/test_relational.py` | 13 | FKs, unicidad, checks, identidad tipada, índice parcial, función de asignación, rollback, outbox y concurrencia |
| `database/document/tests/test_document.py` | 9 | Validador `$jsonSchema`, rechazos, actualización anidada, unicidad de `pg_id` |
| `database/graph/tests/test_graph.py` | 8 | Restricción de identidad, MERGE idempotente, conteos, direcciones, G-01, ruta y CRUD de relación |
| `database/tests/test_coherence.py` | 8 | Coherencia de identificadores y proyecciones entre las tres bases |

## Prueba de concurrencia (RD-05)

`test_concurrencia_ultimo_cupo` crea un proyecto con cupo 1 y dos estudiantes. Dos hilos esperan en una barrera y llaman `fn_crear_asignacion` a la vez. El resultado exigido por la prueba es:

```text
1 éxito (asignación creada)
1 fallo con SQLSTATE RR001 (cupo agotado)
1 sola fila ACTIVA en la base
```

La prueba termina con limpieza explícita de asignaciones, proyecto y estudiantes temporales. Si el `SELECT ... FOR UPDATE` no serializara la admisión, ambos hilos podrían insertar y la prueba fallaría.

## Prueba de rollback

`test_rollback_explicito_no_deja_asignacion` inserta una asignación dentro de una transacción, confirma que es visible dentro de ella y ejecuta `rollback`. Después verifica que el conteo volvió a 0. Esto demuestra que un fallo de validación o de proyección no deja estado parcial.

## Pruebas de coherencia

`test_coherence.py` consulta las tres bases en una sola sesión y afirma:

- todo `pg_id` documental existe en PostgreSQL;
- toda referencia documental (`asesor_id`, `empresa_id`, `carrera_id`) resuelve;
- toda `rubrica_ref` apunta a una versión publicada;
- todo nodo Neo4j existe en `identidad`;
- las etiquetas corresponden al tipo relacional;
- las ofertas del grafo coinciden con la empresa dueña del proyecto en PostgreSQL;
- las competencias solo cuelgan de estudiantes y competencias.

**Resultado:** 38 casos ejecutados contra motores reales, sin mocks, con 0 fallos.
