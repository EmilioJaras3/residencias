# F4 — Evidencia de Neo4j

25 de noviembre de 2026 · Neo4j 2026.10.2 Community · base `neo4j`.

## Inspección de restricciones, etiquetas, relaciones y consultas G-01

Comando:

```powershell
$env:PYTHONUTF8='1'
.\.venv\Scripts\python.exe scripts\inspect_databases.py
```

Salida observada (fragmento Neo4j, código 0):

```text
== Neo4j ==
restricciones:
  entidad_id_unique NODE_PROPERTY_UNIQUENESS ['entidad'] ['id']
etiquetas:
  competencia: 4
  egresado: 1
  empresa: 2
  entidad: 12
  estudiante: 3
  proyecto_residencia: 3
relaciones:
  CONOCE_EGRESADO: 1
  OFRECE_PROYECTO: 3
  REQUIERE_COMPETENCIA: 6
  TIENE_COMPETENCIA: 6
  VINCULADO_A: 1
recomendación Mateo (0202):
  10000000-0000-4000-8000-000000000502: 2
  10000000-0000-4000-8000-000000000501: 1
  10000000-0000-4000-8000-000000000503: 1
ruta Mateo -> Andina: ['10000000-0000-4000-8000-000000000202', '10000000-0000-4000-8000-000000000203', '10000000-0000-4000-8000-000000000402'] saltos=2
```

## Pruebas ejecutadas

Comando:

```powershell
.\.venv\Scripts\python.exe -m pytest database\graph\tests -v
```

Salida (código 0):

```text
database/graph/tests/test_graph.py::test_duplicado_entidad_id_rechazado PASSED [ 12%]
database/graph/tests/test_graph.py::test_merge_idempotente_de_nodo_y_relacion PASSED [ 25%]
database/graph/tests/test_graph.py::test_conteos_de_semilla PASSED       [ 37%]
database/graph/tests/test_graph.py::test_sin_nodos_huerfanos PASSED      [ 50%]
database/graph/tests/test_graph.py::test_direcciones_de_relaciones PASSED [ 62%]
database/graph/tests/test_graph.py::test_recomendacion_g01 PASSED        [ 75%]
database/graph/tests/test_graph.py::test_ruta_contacto_g01 PASSED        [ 87%]
database/graph/tests/test_graph.py::test_crud_de_relacion_propia PASSED  [100%]

============================== 8 passed in 0.80s ==============================
```

## Interpretación de G-01

### Recomendación por competencias

Mateo (`0202`) tiene SIG y Muestreo. La consulta devuelve:

1. **Monitoreo de cuencas** (`0502`) con 2 coincidencias.
2. Seguimiento de manantiales (`0501`) y Cartografía (`0503`) con 1 coincidencia cada uno.

La prueba `test_recomendacion_g01` afirma explícitamente que Monitoreo supera a Cartografía. Además, el orden se desempata por `proyecto_id` ascendente, por lo que el resultado es determinista.

El grafo **no decide disponibilidad**: PostgreSQL es quien confirma que el proyecto esté `ABIERTO` y que el estudiante esté `ACTIVO`. Por eso Seguimiento aparece en el grafo aunque esté cerrado; el backend lo filtrará en F6 y esa separación es intencional.

### Ruta de contacto

La ruta dirigida Mateo → Ana → Andina usa solo `CONOCE_EGRESADO` y `VINCULADO_A`:

```text
['10000000-0000-4000-8000-000000000202',
 '10000000-0000-4000-8000-000000000203',
 '10000000-0000-4000-8000-000000000402']
saltos = 2
```

La prueba verifica además que:

- no existe una arista directa Mateo → Andina (`direct == 0`);
- no hay ruta Mateo → Horizonte con esas relaciones (`no_route == 0`), lo que evita falsos positivos por caminos no dirigidos.

## Qué demuestra esta salida

- La restricción `entidad_id_unique` impide duplicar identidades; `test_duplicado_entidad_id_rechazado` provoca `ConstraintValidationFailed`.
- `MERGE` es idempotente para nodos y relaciones: ejecutar dos veces no crea duplicados.
- Las 12 entidades tienen etiqueta `entidad` y `id`; no hay nodos huérfanos.
- Las 5 relaciones respetan dirección y tipo: estudiante→competencia, proyecto→competencia, estudiante→egresado, egresado→empresa, empresa→proyecto.
- La recomendación y la ruta son consultas reales sobre el grafo, no cálculos en Python.

**Resultado:** el grafo modela contactos y competencias con consultas verificadas y restricciones de identidad activas.
