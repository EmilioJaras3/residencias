# Bases de RedResidencias UPCH

Tres motores, una identidad canónica. PostgreSQL es la fuente de verdad; MongoDB y Neo4j son vistas derivadas con contenido nativo.

## Estructura

```text
database/
  relational/
    schema/001_schema.sql      tablas, checks y FKs
    schema/002_indexes.sql     índices de consulta y unicidad parcial
    schema/003_functions.sql   fn_crear_asignacion transaccional
    data/seed.sql              semilla determinista
    queries/                   consultas de cupo, historial, outbox y alta
    tests/test_relational.py
  document/
    validators/expediente.js
    validators/catalogo_rubricas.js
    data/seed.js
    queries/                   expediente, rúbrica, alta y baja de reporte
    tests/test_document.py
  graph/
    schema/constraints.cypher
    data/seed.cypher
    queries/                   recomendación, ruta, conteos y direcciones
    tests/test_graph.py
  tests/test_coherence.py
```

## Puesta en marcha

Desde la raíz del repositorio:

```powershell
docker compose up -d --wait
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe scripts\bootstrap.py
.\.venv\Scripts\python.exe scripts\check_consistency.py
.\.venv\Scripts\python.exe -m pytest database -v
```

`bootstrap.py --reset` borra y recrea las tres bases. Sin `--reset` solo aplica estructuras y semilla de forma no destructiva.

## Esquema de identificadores

Los UUID son fijos y compartidos entre motores:

| Prefijo | Entidad |
|---|---|
| `...0101`, `...0102` | carreras |
| `...0201`–`...0203` | estudiantes |
| `...0301`–`...0303` | asesores |
| `...0401`, `...0402` | empresas |
| `...0501`–`...0503` | proyectos |
| `...0601`–`...0604` | competencias |
| `...0701`, `...0702` | asignaciones |

MongoDB usa `pg_id` para referenciar la asignación o empresa dueña. Neo4j usa `entidad.id` y etiquetas derivadas (`estudiante`, `egresado`, `empresa`, `proyecto_residencia`, `competencia`).

## Invariantes que impone el motor

- Una sola asignación `ACTIVA` por estudiante (índice parcial).
- Cupo positivo y no superado al crear asignaciones (`fn_crear_asignacion` con `FOR UPDATE`).
- Asesor académico sin empresa; asesor empresarial con empresa y de la misma empresa del proyecto.
- Identidad tipada: una fila de `estudiante` no puede apuntar a un `id` de tipo distinto.
- MongoDB rechaza documentos fuera del `$jsonSchema` (`validationAction: error`, `validationLevel: strict`).
- Neo4j exige `entidad.id` único y ninguna arista sale de un tipo incorrecto.

## Semilla y estados

- Lucía tiene una asignación `ACTIVA` a Seguimiento de manantiales, proyecto que está `CERRADO`. El cierre impide nuevas admisiones, no invalida el historial.
- Monitoreo de cuencas está `ABIERTO` y es el proyecto con más competencias coincidentes para Lucía y Mateo.
- Ana está `EGRESADO` y su asignación a Cartografía está `FINALIZADA`.
- El grafo recomienda por competencias sin decidir disponibilidad; el backend debe consultar PostgreSQL para exigir proyecto `ABIERTO` y estudiante `ACTIVO`.

## Notas de implementación

- `seed.cypher` resuelve cada relación con `MATCH ... MERGE` porque `cypher-shell -f` ejecuta sentencias separadas y las variables no persisten entre ellas.
- Los validadores usan `createCollection` o `collMod`, por lo que se pueden reaplicar sin borrar la colección.
- Las pruebas usan UUID temporales y limpian sus propios datos; la semilla no se modifica.
