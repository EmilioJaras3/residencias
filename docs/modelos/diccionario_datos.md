# Diccionario y coherencia cruzada

Tipos lógicos, sin DDL ni contrato de sincronización. Los UUID PostgreSQL son identidad canónica. MongoDB conserva referencias o contenido documental propio; Neo4j conserva IDs de extremos y relaciones propias. Los IDs internos de MongoDB son cadenas opacas subordinadas, nunca una identidad relacional.

## Entidades PostgreSQL

Los tamaños y la nulabilidad se precisan en la tabla de atributos del [modelo relacional](relacional.md). Sus claves foráneas de entidad tienen tipo UUID; las referencias opcionales admiten nulos.

| Entidad/campo | Tipo lógico y significado | Autoridad / regla |
|---|---|---|
| `identidad.id`, `tipo`, `creado_en` | UUID global; texto enumerado con el tipo; instante con zona horaria de alta del registro técnico. | PostgreSQL; RD-01. Cada tabla tipada requiere FK `(id,tipo)` coincidente. |
| `carrera.codigo`, `nombre`, `activa` | Texto de código estable y nombre; booleano de disponibilidad del catálogo académico. | PostgreSQL; RD-01/02. Mongo solo referencia el ID para el contexto de rúbrica. |
| `estudiante.matricula`, `nombre`, `carrera_id`, `estado` | Matrícula y nombre de texto; UUID de carrera y texto enumerado `ACTIVO`/`EGRESADO`. | PostgreSQL; RD-01/02/03. Neo4j replica el UUID y deriva etiqueta `egresado` del estado, no el catálogo completo. |
| `asesor.nombre`, `tipo_asesor`, `empresa_id` | Nombre, rol `ACADEMICO`/`EMPRESARIAL` y empresa solo para asesor empresarial. | PostgreSQL; RD-01/06. Mongo referencia asesor por UUID, sin duplicar el rol. |
| `empresa.nombre`, `activa` | Nombre de texto y booleano de disponibilidad de la entidad receptora. | PostgreSQL; RD-01/02/07. Mongo y Neo4j referencian ID, no replican catálogo. |
| `proyecto_residencia.nombre`, `modalidad`, `cupo`, `empresa_id`, `estado` | Nombre de texto, modalidad enumerada, entero positivo de capacidad, UUID de receptor y texto enumerado `ABIERTO`/`CERRADO`. | PostgreSQL; RD-01/02/03/05/07. Grafo conserva solo ID; cupo/estado no se copian. |
| `asignacion.estudiante_id`, `proyecto_id`, asesores, `estado`, `fecha_asignacion` | UUID de estudiante, proyecto y asesores, estado enumerado y fecha civil de la asignación. Conserva el historial del vínculo. | PostgreSQL; RD-01/02/04/05/06/07. `expediente.pg_id` referencia `asignacion.id`; no copia estado. |
| `competencia.codigo`, `nombre`, `activa` | Código y nombre de texto; booleano de disponibilidad en el catálogo oficial. | PostgreSQL para catálogo/UUID; Neo4j para relaciones de posesión y requisitos. RD-01/02/10/11. |

Todos los `_id` de entidades son UUID. Cada tabla tipada fija su discriminador y referencia `(id,tipo)`; `entidad.id` de Neo4j representa el UUID como texto minúsculo. `rubrica_ref` es la referencia histórica compuesta `(empresa_id,carrera_id,version_rubrica)`: empresa/carrera son UUID PG; versión es entero positivo propio de Mongo.

## Contenido MongoDB

| Elemento | Contenido e identificadores | Dueño y regla |
|---|---|---|
| `expediente` raíz | `pg_id` igual a `asignacion.id`, `schema_version` entero y arreglo `reportes`; no repite los IDs de estudiante, proyecto, empresa ni carrera en la raíz. | Mongo posee documento/contenido; PG posee asignación e identidad referenciada. Como máximo un documento por `pg_id` (RD-08). `_id` físico es distinto de `pg_id`. |
| `reportes[]` | `id_reporte` (cadena opaca Mongo), `periodo` `YYYY-MM`, `contenido` y `evaluaciones[]`. | Mongo; subordinado al expediente. Único por expediente+periodo (RD-08). |
| `evaluaciones[]` | `id_evaluacion` opaco, `asesor_id` UUID de PG, `rubrica_ref` compuesta empresa/carrera/version, `respuestas[]`. | Mongo posee evaluación; PG autoridad de asesor, empresa y carrera. RD-06/09. |
| `respuestas[]` | `codigo_criterio`, `valor`, `comentario` opcional. | Mongo; valores se validan contra la versión referida; no se copian criterios completos a la evaluación (RD-09). |
| `catalogo_rubricas` raíz | `pg_id` igual a `empresa.id`, `schema_version` entero, `versiones[]`; cardinalidad `0..1` documento por empresa. | Mongo posee catálogo de criterios; ID empresa remite a PG. `_id` físico no sustituye `pg_id` (RD-02/09). |
| `versiones[]` / `criterios[]` | Versión con `carrera_id`, `version_rubrica` entero positivo y criterios; criterio con `codigo_criterio`, `nombre`, `tipo_respuesta` y `obligatorio` opcional. | Mongo posee definición; versiones publicadas inmutables. Existencia y unicidad se comprueban en el servicio; un JSON Schema derivado verifica tipos y criterios obligatorios de la variante (RD-09). |

Los IDs anidados `id_reporte`/`id_evaluacion` son cadenas Mongo opacas no vacías, no UUID de entidad PG. `_id` de Mongo identifica físicamente el documento; `pg_id` es referencia canónica única a asignación o empresa. No hay snapshots completos de rúbrica por evaluación: cada evaluación conserva la referencia inmutable a su versión histórica. La estructura no afirma validación `$jsonSchema` aplicada.

## Proyecciones Neo4j

| Nodo/arista | Referencia/campos y autoridad | Regla |
|---|---|---|
| `entidad` + etiquetas `estudiante`, `egresado`, `proyecto_residencia`, `empresa`, `competencia` | `entidad.id` es UUID PG minúsculo. `egresado` es etiqueta adicional por `estudiante.estado=EGRESADO`, no nueva identidad. No se replica el catálogo ni el estado/cupo de proyecto. | PostgreSQL para identidades/estados; Neo4j para relaciones. RD-01/02/10. |
| `TIENE_COMPETENCIA` | `estudiante→competencia`, par ordenado único; relación propia sin atributos copiados. | Neo4j; RD-02/10/11. |
| `REQUIERE_COMPETENCIA` | `proyecto_residencia→competencia`, par ordenado único; relación propia. | Neo4j; RD-02/10/11. |
| `CONOCE_EGRESADO` | `estudiante→egresado`, dirigido, par único y sin autoenlace. | Neo4j; RD-02/10/11. |
| `VINCULADO_A` | `egresado→empresa`, dirigido, par único y sin autoenlace. | Neo4j; RD-02/10/11. |
| `OFRECE_PROYECTO` | `empresa→proyecto_residencia`, arista derivada de `proyecto_residencia.empresa_id` en PG; no es contacto. | PG autoridad; Neo4j proyección de solo lectura para las operaciones del dominio. RD-02/07/10. |

## Matriz de coherencia cruzada

«Campos replicados» especifica cada referencia/proyección externa; una relación propia no es réplica de atributos. Cuando no hay duplicación se indica **ninguno**.

| Entidad, subcontenido o arista | Presencia/campos replicados | Fuente de verdad | Motivo | Reglas |
|---|---|---|---|---|
| Identidad tipada | PG: `id,tipo`; Mongo: solo referencias enumeradas abajo; Neo4j: `entidad.id` | PG | UUID compartido; discriminador evita cruce de subtipos. | RD-01 |
| Carrera | PG: registro; Mongo: `rubrica_ref.carrera_id`, `versiones[].carrera_id`; Neo4j: ninguno | PG | Contexto de rúbrica sin copiar catálogo. | RD-01/02/09 |
| Estudiante | PG: registro; Mongo: ninguno; Neo4j: UUID en nodo `estudiante`, etiqueta `egresado` derivada | PG | Contacto/recomendación por ID; estado oficial no se duplica. | RD-01/02/03/10 |
| Asesor | PG: registro; Mongo: `evaluaciones[].asesor_id`; Neo4j: ninguno | PG | Referir autor sin duplicar rol/atributos. | RD-01/02/06 |
| Empresa | PG: registro; Mongo: `catalogo_rubricas.pg_id`, `rubrica_ref.empresa_id`; Neo4j: UUID en nodo `empresa` | PG | Contexto de rúbrica y extremo de contacto, sin catálogo espejo. | RD-01/02/09/10 |
| Proyecto | PG: registro; Mongo: ninguno; Neo4j: UUID en nodo proyecto y relación derivada `OFRECE_PROYECTO` desde `empresa_id` | PG | Coincidencia por competencias sin copiar cupo/estado; filtro organizacional derivado. | RD-01/02/03/07/10/11 |
| Asignación | PG: registro; Mongo: `expediente.pg_id=asignacion.id`; Neo4j: ninguno | PG | Unir expediente a asignación sin copiar historial/estado. | RD-01/02/04/08 |
| Competencia | PG: catálogo; Mongo: ninguno; Neo4j: UUID en nodo `competencia` | PG para catálogo; Neo4j para relaciones | Compartir ID sin replicar catálogo; relaciones son propias del grafo. | RD-01/02/10/11 |
| Expediente | PG: ninguno; Mongo: `pg_id`, `schema_version`, contenido; Neo4j: ninguno | Mongo para documento; PG para asignación referida | Un documento por asignación sin duplicar autoridad del estado. | RD-02/08 |
| Reporte | PG: ninguno; Mongo: ID subordinado, periodo/contenido/evaluaciones; Neo4j: ninguno | Mongo | Contenido mensual flexible. | RD-08 |
| Evaluación | PG: asesor/empresa/carrera referenciados; Mongo: id subordinado, `asesor_id`, `rubrica_ref`, respuestas; Neo4j: ninguno | Mongo para evaluación; PG para refs oficiales | Respuesta con contexto sin snapshot de rúbrica. | RD-06/09 |
| Catálogo/versión/criterio de rúbrica | PG: UUID empresa/carrera; Mongo: criterios, versiones, `schema_version`; Neo4j: ninguno | Mongo para criterios/versiones | Variantes históricas por empresa/carrera; versiones inmutables. | RD-02/09 |
| `TIENE_COMPETENCIA` | PG: ninguno; Mongo: ninguno; Neo4j: arista propia, sin campos replicados | Neo4j | Hecho de competencias del estudiante. | RD-02/10/11 |
| `REQUIERE_COMPETENCIA` | PG: ninguno; Mongo: ninguno; Neo4j: arista propia, sin campos replicados | Neo4j | Hecho de requisito del proyecto. | RD-02/10/11 |
| `CONOCE_EGRESADO` | PG: ninguno; Mongo: ninguno; Neo4j: arista propia, sin campos replicados | Neo4j | Relación dirigida de contacto. | RD-02/10/11 |
| `VINCULADO_A` | PG: ninguno; Mongo: ninguno; Neo4j: arista propia, sin campos replicados | Neo4j | Vínculo dirigido de contacto egresado-empresa. | RD-02/10/11 |
| `OFRECE_PROYECTO` | PG: `proyecto_residencia.empresa_id`; Mongo: ninguno; Neo4j: arista derivada solo lectura | PG | Organización/filtro de proyectos; jamás ruta de contacto ni autoridad inversa. | RD-02/07/10 |

El perfil integrado conserva **ausente confirmado** (consulta válida del contexto sin dato) distinto de **no disponible** (no se pudo consultar). Un nodo esperado pero no proyectado se informa como desconocido por desfase, no como resultado vacío. Una relación de grafo propia no equivale a copiar el mismo dato en PG; la matriz distingue dueño de referencia.
