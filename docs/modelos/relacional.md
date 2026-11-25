# Modelo lógico relacional — PostgreSQL

PostgreSQL es dueño de la identidad oficial, el catálogo relacional y el estado de asignación. Se proponen ocho tablas lógicas; esto no es DDL, una migración ni una decisión de sintaxis de motor.

## Identidad tipada

`identidad.id` es un UUID globalmente único e inmutable. `identidad.tipo` acepta solo `CARRERA`, `ESTUDIANTE`, `ASESOR`, `EMPRESA`, `PROYECTO_RESIDENCIA`, `ASIGNACION` o `COMPETENCIA`. La tabla tiene PK `id` y unicidad `(id,tipo)`. Cada una de las siete tablas tipadas tiene `id` como PK, una columna `tipo` restringida al valor fijo que le corresponde y FK compuesta `(id,tipo)` a `identidad(id,tipo)`. No basta una FK simple por `id`: el discriminador compuesto impide que una tabla tipada cruce subtipos. Un mismo UUID no puede representar dos tipos porque el registro de identidad tiene un solo discriminador. Crear identidad y su fila tipada es una sola unidad lógica.

## Tablas y atributos mínimos

| Tabla | Atributos lógicos propuestos | Restricciones principales |
|---|---|---|
| `identidad` | `id UUID`, `tipo VARCHAR(24)`, `creado_en TIMESTAMPTZ` | PK global `id`; `UNIQUE(id,tipo)`; lista cerrada de siete discriminadores. |
| `carrera` | `id UUID`, `tipo='CARRERA'`, `codigo VARCHAR(24)`, `nombre VARCHAR(120)`, `activa BOOLEAN` | PK `id`; FK compuesta tipada; código único. |
| `estudiante` | `id UUID`, `tipo='ESTUDIANTE'`, `matricula VARCHAR(32)`, `nombre VARCHAR(120)`, `carrera_id UUID`, `estado VARCHAR(12)` | PK/FK compuesta; matrícula única; FK a `carrera`; estado `ACTIVO` o `EGRESADO`. |
| `asesor` | `id UUID`, `tipo='ASESOR'`, `nombre VARCHAR(120)`, `tipo_asesor VARCHAR(16)`, `empresa_id UUID NULL` | PK/FK compuesta; tipo `ACADEMICO` o `EMPRESARIAL`; académico requiere empresa nula, empresarial requiere empresa. `empresa_id` FK a `empresa`. |
| `empresa` | `id UUID`, `tipo='EMPRESA'`, `nombre VARCHAR(160)`, `activa BOOLEAN` | PK/FK compuesta. Nombre para presentación, no identificador estable. |
| `proyecto_residencia` | `id UUID`, `tipo='PROYECTO_RESIDENCIA'`, `nombre VARCHAR(160)`, `modalidad VARCHAR(20)`, `cupo INTEGER`, `empresa_id UUID`, `estado VARCHAR(12)` | PK/FK compuesta; modalidad `RESIDENCIA`/`SERVICIO_SOCIAL`; `cupo > 0`; estado `ABIERTO`/`CERRADO`; FK requerida a empresa receptora (**supuesto E2 para ambas modalidades**). |
| `asignacion` | `id UUID`, `tipo='ASIGNACION'`, `estudiante_id UUID`, `proyecto_id UUID`, `asesor_academico_id UUID`, `asesor_empresa_id UUID NULL`, `estado VARCHAR(12)`, `fecha_asignacion DATE` | PK/FK compuesta; estudiante, proyecto y asesor académico requeridos; asesor de empresa opcional; estado `ACTIVA`/`FINALIZADA`/`CANCELADA`. |
| `competencia` | `id UUID`, `tipo='COMPETENCIA'`, `codigo VARCHAR(64)`, `nombre VARCHAR(120)`, `activa BOOLEAN` | PK/FK compuesta; código único y estable. Catálogo oficial; asociaciones son propiedad de Neo4j. |

Los tipos físicos deberán elegirse durante implementación. `tipo` es `NOT NULL` en `identidad` y las siete tablas tipadas. Las columnas `tipo='...'` representan discriminadores fijos y requieren una restricción de valor fijo además de la FK compuesta. Todos los campos `_id` son UUID canónicos. El asesor empresarial opcional y `empresa` receptora común a ambas modalidades son **supuestos explícitos E2**, no hechos institucionales verificados.

## Cardinalidades y reglas

- Cada estudiante tiene una carrera de referencia; una carrera puede tener cero o muchos estudiantes.
- Cada proyecto tiene exactamente una empresa receptora; una empresa puede recibir cero o muchos proyectos.
- Una asignación referencia exactamente un estudiante y un proyecto. Cada uno puede tener historial de muchas asignaciones.
- Cada asignación tiene exactamente un asesor académico y cero o un asesor empresarial. El rol debe coincidir; si se indica asesor empresarial, su `empresa_id` debe ser el de la empresa del proyecto.
- Claves foráneas de `asignacion`: `estudiante_id → estudiante.id`, `proyecto_id → proyecto_residencia.id`, `asesor_academico_id → asesor.id` y `asesor_empresa_id → asesor.id` si está informado. Estas referencias no sustituyen las reglas que comprueban el rol y la empresa del asesor.
- La asignación permite cero o un expediente, propiedad de MongoDB. Competencias se catalogan aquí, pero los enlaces estudiante/proyecto–competencia se mantienen en Neo4j.
- Solo `ACTIVA` ocupa cupo; `FINALIZADA` y `CANCELADA` liberan ocupación. Un proyecto cerrado no admite altas nuevas, pero sus asignaciones históricas siguen consultables.

## Cupo, concurrencia y rollback

El cupo es un agregado y **no** se expresa como un `CHECK` simple. Para una nueva asignación, la operación futura serializa admisiones del mismo proyecto (por ejemplo, bloqueando su fila dentro de la transacción), confirma que el proyecto esté `ABIERTO` y que el estudiante esté `ACTIVO`, cuenta las asignaciones `ACTIVA` e inserta en esa misma transacción solo si el conteo previo es menor que el cupo. Si una operación aumenta la ocupación o reduce el cupo, debe preservar el mismo invariante: el cupo nunca puede quedar por debajo de la ocupación.

Una unicidad parcial de `asignacion.estudiante_id` para estado `ACTIVA` protege también la regla de máximo una activa por persona, incluso al competir por proyectos distintos. Si una escritura falla antes de `commit`, se ejecuta `rollback` y no queda asignación parcial. En el rollback hipotético de un solo escritor, sin otra solicitud confirmada, el cupo queda disponible; no se revierte ni libera una plaza que otro escritor concurrente ya confirmó.

## Índices propuestos y consulta que atienden

| Índice lógico | Consulta o regla atendida |
|---|---|
| PK `identidad(id)` y `UNIQUE(id,tipo)` | Resolver UUID y validar referencia tipada. |
| `UNIQUE(carrera.codigo)` | Resolver carrera por código. |
| `UNIQUE(estudiante.matricula)` | Buscar por matrícula y evitar duplicados. |
| `(estudiante.carrera_id, estudiante.estado)` | Listar por carrera y filtrar activos/egresados. |
| `(asesor.empresa_id, asesor.tipo_asesor)` | Encontrar asesores empresariales y validar empresa/rol. |
| `(proyecto_residencia.empresa_id, estado, modalidad)` | Filtrar proyectos de una empresa por estado y modalidad. |
| Único parcial `asignacion(estudiante_id) WHERE estado='ACTIVA'` | Encontrar y proteger la única asignación activa (RD-04). |
| `(asignacion.proyecto_id, asignacion.estado)` | Contar cupo activo y consultar historial por proyecto. |
| `UNIQUE(competencia.codigo)` | Resolver competencia por clave estable. |

Las PK y restricciones únicas ya implican índices; no se agrega un índice por cada columna.
