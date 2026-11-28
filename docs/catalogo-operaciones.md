# Catálogo de operaciones y consultas

Este catálogo documenta los 19 casos directos de `scripts/run_catalog.py` y los 10 chequeos HTTP de `scripts/run_catalog_api.py`. La evidencia describe la captura disponible; un caso esperado o no observado no se presenta como ejecutado.

## Alcance y lectura

La guía oficial, §7.5, pide identificar propósito, bases, entradas y validaciones, salida esperada, casos normales/límite/error y evidencia. En las tablas, **normal/error observado** indica la clase y el resultado de la captura; **no ejecutado** indica que el script no hizo esa variante. Las entradas son valores sembrados por los scripts, no argumentos de línea de comandos. Las validaciones nombradas son las que el runner realmente impone; una consulta sin `validate` solo registra que terminó sin excepción.

Las claves `OP-*` remiten al campo `code` en `f5_catalogo_20261127T224507Z.json`; `API-*` remiten a `code` en `f7_catalogo_api_20261127T224518Z.json`. Ambos archivos están incluidos en [RedResidencias-evidencias.zip](../../../outputs/RedResidencias-evidencias.zip) en la entrega. El runner escribe un archivo hermano con marca temporal para conservar evidencia anterior. No se modifican los JSON históricos.

## Operaciones directas

### Base relacional — PostgreSQL

| ID | Propósito | Base | Entrada y validación efectiva | Salida esperada / observada | Casos normal, límite y error | Evidencia |
|---|---|---|---|---|---|---|
| `OP-REL-01` | Listar estudiantes de una carrera, ordenados por matrícula. | PostgreSQL | `CARRERA_AMB`; filtra `estudiante.carrera_id`, sin validar cantidad ni estado. | `{total, estudiantes}`; captura: 4 IDs. | Normal observado; carrera vacía/inexistente y error no ejecutados. | `f5_catalogo_20261127T224507Z.json` · `OP-REL-01` |
| `OP-REL-02` | Crear y limpiar un estudiante temporal válido. | PostgreSQL | UUID nuevo, matrícula `CAT` + 8 hex, carrera sembrada; inserta identidad y estudiante; no hay validación adicional. | `{creado_y_limpiado, matricula}`; inserción y limpieza observadas. | Normal observado; límites de matrícula/campos y error no ejecutados. | `f5_catalogo_20261127T224507Z.json` · `OP-REL-02` |
| `OP-REL-03` | Rechazar una carrera inexistente por clave foránea. | PostgreSQL | UUID y matrícula nuevos; usa una carrera UUID no creada; captura `ForeignKeyViolation`. | `{rechazado: true, sqlstate}`; observado `23503`. | Error observado; estudiante válido y otros límites no ejecutados aquí. | `f5_catalogo_20261127T224507Z.json` · `OP-REL-03` |
| `OP-REL-04` | Consultar cupo y asignaciones activas de un proyecto. | PostgreSQL | Proyecto `...0502`; agrega asignaciones `ACTIVA`; valida que cupo/ocupación sean enteros y ocupación ≤ cupo. | `{proyecto, cupo, ocupacion_activa}`; observado cupo 2, ocupación 0. | Normal observado; cupo agotado/ocupación igual al límite y error no ejecutados. | `f5_catalogo_20261127T224507Z.json` · `OP-REL-04` |
| `OP-REL-05` | Crear una asignación válida y retirar sus registros temporales. | PostgreSQL | Estudiante temporal, proyecto `...0502`, asesores `...0301` y `...0303`; ejecuta `fn_crear_asignacion`. | `{asignacion_creada_y_limpiada}`; creación y limpieza observadas. | Normal observado; límite de cupo y rechazo no ejecutados en esta operación. | `f5_catalogo_20261127T224507Z.json` · `OP-REL-05` |
| `OP-REL-06` | Rechazar asignación a proyecto cerrado (RR003). | PostgreSQL | Estudiante temporal y proyecto cerrado `...0501`; valida rechazo y SQLSTATE RR003. | `{rechazado, sqlstate, proyecto}`; observado `RR003`. | Error observado; proyecto abierto normal y cupo límite no ejecutados aquí. | `f5_catalogo_20261127T224507Z.json` · `OP-REL-06` |
| `OP-REL-07` | Rechazar asignación duplicada de estudiante/proyecto (RR002). | PostgreSQL | Estudiante sembrada `...0201`, proyecto `...0502`, asesores `...0301`/`...0303`; valida rechazo y SQLSTATE RR002. | `{rechazado, sqlstate, estudiante}`; revisión actual observó `RR002`. | Error observado; asignación nueva normal y límite de cupo no ejecutados aquí. | `f5_catalogo_20261127T224507Z.json` · `OP-REL-07` |
| `OP-REL-08` | Consultar historial de asignaciones de una estudiante. | PostgreSQL | Estudiante `...0201`; join con proyecto y orden descendente por fecha; sin validar filas. | `{estudiante, total, estados}`; observado 1 estado `ACTIVA`. | Normal observado; historial vacío/múltiple y error no ejecutados. | `f5_catalogo_20261127T224507Z.json` · `OP-REL-08` |

### Base documental — MongoDB

| ID | Propósito | Base | Entrada y validación efectiva | Salida esperada / observada | Casos normal, límite y error | Evidencia |
|---|---|---|---|---|---|---|
| `OP-DOC-01` | Insertar, verificar y limpiar un expediente válido. | MongoDB `redresidencias.expediente` | UUID nuevo, schema v1, reporte `2026-08`; verifica conteo por `pg_id`. | `{insertado_y_limpiado, documentos_verificados}`; observado `true`, 1. | Normal observado; reporte vacío/límite y error no ejecutados. | `f5_catalogo_20261127T224507Z.json` · `OP-DOC-01` |
| `OP-DOC-02` | Leer expediente y cantidad de reportes por `pg_id`. | MongoDB `redresidencias.expediente` | `pg_id` sembrado `...0701`; proyecta `pg_id`/`reportes`; presupone que el documento existe. | `{pg_id, reportes}`; observado un reporte. | Normal observado; ID inexistente y error no ejecutados. | `f5_catalogo_20261127T224507Z.json` · `OP-DOC-02` |
| `OP-DOC-03` | Actualizar una respuesta dentro de arreglos anidados. | MongoDB `redresidencias.expediente` | Documento temporal con reporte `r1`, evaluación `e1` y criterio `metodo_ambiental`; filtros de arreglo `$[r]`, `$[e]`, `$[x]`. | `{modified_count}`; observado 1. | Normal observado; ruta anidada ausente/límite y error no ejecutados. | `f5_catalogo_20261127T224507Z.json` · `OP-DOC-03` |
| `OP-DOC-04` | Rechazar un período fuera de formato/rango. | MongoDB `redresidencias.expediente` | Inserta `periodo: 2026-13`; espera `WriteError`. | `{rechazado, code}`; observado rechazo, código 121. | Error observado; período válido normal y otros límites no ejecutados aquí. | `f5_catalogo_20261127T224507Z.json` · `OP-DOC-04` |
| `OP-DOC-05` | Rechazar `pg_id` duplicado. | MongoDB `redresidencias.expediente` | Inserta dos documentos temporales con el mismo UUID; espera `DuplicateKeyError`. | `{rechazado, code}`; observado rechazo, código 11000. | Error observado; inserción única normal y otros límites no ejecutados aquí. | `f5_catalogo_20261127T224507Z.json` · `OP-DOC-05` |
| `OP-DOC-06` | Consultar versión de rúbrica por empresa, carrera y versión. | MongoDB `redresidencias.catalogo_rubricas` | Empresa `...0401`, carrera `...0101`, versión 1; usa `$elemMatch` y proyección `versiones.$`; presupone resultado. | `{empresa, carrera, version, criterios}`; versión 1 con dos criterios. | Normal observado; combinación sin rúbrica y error no ejecutados. | `f5_catalogo_20261127T224507Z.json` · `OP-DOC-06` |

### Base de grafo — Neo4j

| ID | Propósito | Base | Entrada y validación efectiva | Salida esperada / observada | Casos normal, límite y error | Evidencia |
|---|---|---|---|---|---|---|
| `OP-GRA-01` | Recomendar proyectos por competencias compartidas. | Neo4j, base `neo4j` | Estudiante Mateo `...0202`; cuenta competencias distintas coincidentes y ordena por cantidad/ID. | `{estudiante, resultados: [[proyecto, coincidencias]]}`; observados 3 proyectos (2, 1, 1 coincidencias). | Normal observado; sin coincidencias y error no ejecutados. | `f5_catalogo_20261127T224507Z.json` · `OP-GRA-01` |
| `OP-GRA-02` | Hallar ruta más corta entre estudiante y empresa. | Neo4j, base `neo4j` | Estudiante `...0202`, empresa `...0402`; recorre relaciones `CONOCE_EGRESADO`/`VINCULADO_A`. | `{nodos, saltos}`; observada ruta de 3 nodos y 2 saltos. | Normal observado; sin ruta/límite de longitud y error no ejecutados. | `f5_catalogo_20261127T224507Z.json` · `OP-GRA-02` |
| `OP-GRA-03` | Contar nodos por etiqueta y relaciones por tipo. | Neo4j, base `neo4j` | Consultas globales, sin parámetros ni validación de contenido. | `{etiquetas, relaciones}`; captura contiene 6 etiquetas y 5 tipos de relación. | Normal observado; grafo vacío/límite y error no ejecutados. | `f5_catalogo_20261127T224507Z.json` · `OP-GRA-03` |
| `OP-GRA-04` | Comprobar idempotencia de dos `MERGE` de nodos y una relación. | Neo4j, base `neo4j` | Dos UUID nuevos; repite escrituras dos veces, cuenta nodos/aristas y elimina los temporales. | `{nodos, relaciones}`; observados 2 y 1 tras ambas escrituras. | Normal/idempotencia observados; colisión/error no ejecutados. | `f5_catalogo_20261127T224507Z.json` · `OP-GRA-04` |

### Operación integrada

| ID | Propósito | Base | Entrada y validación efectiva | Salida esperada / observada | Casos normal, límite y error | Evidencia |
|---|---|---|---|---|---|---|
| `OP-INT-01` | Ejecutar el comprobador de coherencia de identidades y proyecciones. | PostgreSQL + MongoDB + Neo4j, vía `scripts/check_consistency.py` | Sin argumentos. Usa el mismo intérprete y un estado distinto de cero falla la operación. | Éxito: `{returncode: 0, ultima_linea}` con resultado de coherencia. Error: operación fallida; no se avala consistencia. | Normal: referencias válidas. Límite: estructuras vacías, no probado aquí. Error: inconsistencia reproducida en la captura anterior y rechazo cubierto por prueba unitaria. | `f5_catalogo_20261127T224507Z.json` · `OP-INT-01` (histórica; falsamente marcada `ok`) |

## Chequeos HTTP de API

Las diez filas son peticiones `GET`/`POST` al servidor local sembrado. `validate_response` exige HTTP 200 y además la forma/semántica indicada; no hay pruebas negativas de autorización ni de entrada en este runner. El usuario autenticado y CSRF se seleccionan por rol dentro del script. La ruta y el método son las entradas; no se envían cuerpos JSON en estas diez llamadas.

| ID | Propósito | Dependencias | Entrada y validación efectiva | Salida esperada / observada | Casos normal, límite y error | Evidencia |
|---|---|---|---|---|---|---|
| `API-01` | Comprobar salud de motores y outbox. | HTTP API; PostgreSQL, MongoDB y Neo4j | `GET /api/health`; exige `status=ok`, tres motores `true` y `pending_outbox` entero. | Objeto de salud con campos validados; HTTP 200 y contrato válido. | Normal observado; motor degradado, límite/error no ejecutados. | `f7_catalogo_api_20261127T224518Z.json` · `API-01` |
| `API-02` | Listar estudiantes. | HTTP API + PostgreSQL | `GET /api/students`; exige arreglo no vacío con objetos que incluyan `id`. | Lista de registros con ID; HTTP 200, válida. | Normal observado; vacío, paginación/límite y error no ejecutados. | `f7_catalogo_api_20261127T224518Z.json` · `API-02` |
| `API-03` | Listar proyectos. | HTTP API + PostgreSQL | `GET /api/projects`; exige arreglo no vacío con objetos que incluyan `id`. | Lista de registros con ID; HTTP 200, válida. | Normal observado; vacío, paginación/límite y error no ejecutados. | `f7_catalogo_api_20261127T224518Z.json` · `API-03` |
| `API-04` | Leer estudiante por ID. | HTTP API + PostgreSQL | `GET /api/students/…0201`; exige ID sembrado y matrícula no vacía. | Objeto estudiante; HTTP 200, contrato válido. | Normal observado; ID ausente/mal formado y error no ejecutados. | `f7_catalogo_api_20261127T224518Z.json` · `API-04` |
| `API-05` | Obtener recomendaciones de estudiante. | HTTP API + PostgreSQL + Neo4j | `GET /api/graph/recommendations/…0202` como estudiante; exige lista no vacía, `proyecto_id`, coincidencias enteras y competencias en arreglo. | Lista de recomendaciones; HTTP 200, contrato válido. | Normal observado; lista vacía/entrada inválida y error no ejecutados. | `f7_catalogo_api_20261127T224518Z.json` · `API-05` |
| `API-06` | Consultar ruta de contacto estudiante-empresa. | HTTP API + PostgreSQL + Neo4j | `GET /api/graph/contact-route` con IDs `…0202` y `…0402`; exige `nodos` arreglo, `existe` booleano y `saltos` nulo o entero. | Objeto `{nodos, existe, saltos}`; HTTP 200, contrato válido. | Normal observado; ruta inexistente/IDs inválidos y error no ejecutados. | `f7_catalogo_api_20261127T224518Z.json` · `API-06` |
| `API-07` | Leer expediente de estudiante. | HTTP API + PostgreSQL + MongoDB | `GET /api/expedientes/…0701` como rol de expediente; exige `pg_id` y arreglo `reportes`. | Objeto expediente; HTTP 200, contrato válido. | Normal observado; expediente ausente y error no ejecutados. | `f7_catalogo_api_20261127T224518Z.json` · `API-07` |
| `API-08` | Consultar diferencias del estado derivado. | HTTP API + PostgreSQL + MongoDB + Neo4j | `GET /api/outbox/diff`; exige booleano `ok=true` y arreglos `missing_in_derived`/`extra_in_derived`. | Objeto de diff sin divergencias; HTTP 200, contrato válido. | Normal observado; divergencia/límite y error no ejecutados. Complementa `OP-INT-01`, cuyo snapshot previo detectó una entidad huérfana. | `f7_catalogo_api_20261127T224518Z.json` · `API-08` |
| `API-09` | Procesar eventos pendientes del outbox. | HTTP API + PostgreSQL; proyecciones en MongoDB o Neo4j según el evento | `POST /api/outbox/run`, sin cuerpo; exige enteros no negativos `processed`, `failed`, `considered` y `failed=0`. | Objeto de conteos sin fallos; HTTP 200, contrato válido. | Normal observado; fallo parcial, concurrencia/límite y error no ejecutados. | `f7_catalogo_api_20261127T224518Z.json` · `API-09` |
| `API-10` | Reconciliar estado derivado. | HTTP API + PostgreSQL + MongoDB + Neo4j | `POST /api/outbox/reconcile`, sin cuerpo; exige `repaired` entero y `diff_after.ok=true`. | Objeto de reparación con diff limpio; HTTP 200, contrato válido. | Normal observado; reparación con cambios, límite y error no ejecutados. | `f7_catalogo_api_20261127T224518Z.json` · `API-10` |

## Alcance de la evidencia y revisión de casos

- La captura directa anterior marcaba 19/19 como `ok`, pero `OP-INT-01` devolvió código 1 e informó una incoherencia. Esa captura no demuestra consistencia. El runner actualizado exige código cero; los resultados nuevos se registran por separado.
- La [reproducción posterior](pruebas/evidencias/f5_catalogo_20261128T011710Z.json) registra 19/19 con `OP-INT-01` en código cero y `OP-REL-07` confirmando `RR002`. Cada resultado se identifica por `code` en el JSON. Es una ejecución nueva del catálogo directo, no del API ni de la medición previa.
- `OP-REL-07` en el runner y en la evidencia reciente valida el rechazo de duplicado **RR002**. El archivo histórico `docs/pruebas/evidencias/f5_catalogo.json` registra **RR004** para ese ID y corresponde al catálogo/captura anterior a la corrección; se conserva para auditoría, no como resultado vigente. La evidencia reciente no se atribuye retrospectivamente a esa versión anterior.
- La evidencia ejecutada cubre casos normales y errores puntuales descritos arriba, no todas las variantes límite/error que la guía pide documentar. Las variantes no ejecutadas quedan explícitamente marcadas; no se infieren de una consulta exitosa.
- El runner API solo valida HTTP 200: no demuestra por sí mismo políticas negativas de acceso, validación de parámetros ni errores de servicio. Para ampliar esas pruebas se requieren operaciones negativas separadas, no una reinterpretación de estas filas.

## I-01: perfil integrado del estudiante

- **Propósito y motores:** `GET /api/profile/me` combina la ficha y asignación de PostgreSQL, el expediente propio de MongoDB y recomendaciones y afinidad de Neo4j.
- **Entrada y validaciones:** sesión de estudiante con identidad asociada. La ruta no recibe un selector de estudiante. Los compañeros activos se identifican por coincidencias de competencias; se devuelven únicamente nombre y competencias compartidas.
- **Salida esperada:** `operation_status` y tres secciones `{status, data}`. Una fuente indisponible no convierte el estado en vacío confirmado ni elimina datos de las otras fuentes.
- **Casos:** Lucía con expediente y Mateo como compañero afín; estudiante sin asignación activa; fuente indisponible; Coordinación u otro rol sin permiso. Véanse `tests/unit/test_profile.py`, `tests/integration/test_api.py` y `tests/e2e/test_ui.py`. El catálogo directo de 19 operaciones y el catálogo API de 10 no se reinterpretan como evidencia de I-01.
