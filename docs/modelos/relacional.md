# Modelo lógico relacional — PostgreSQL

PostgreSQL es dueño de la identidad oficial, el catálogo relacional, el estado de asignación y los registros técnicos de autenticación/autorización. Se conservan exactamente ocho tablas lógicas de dominio; se proponen por separado dos tablas técnicas (`cuenta_usuario`, `sesion_usuario`) fuera de `identidad`, sin proyección a MongoDB/Neo4j. Esto no es DDL, una migración ni una decisión de sintaxis de motor.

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

## Tablas técnicas de autenticación (fuera de las ocho tablas de dominio)

| Tabla técnica | Atributos lógicos propuestos | Restricciones principales |
|---|---|---|
| `cuenta_usuario` | `id UUID`, `identificador_login VARCHAR` (valor canónico ya normalizado), `password_hash TEXT`, `rol VARCHAR(16)`, `estudiante_id UUID NULL`, `asesor_id UUID NULL`, `activa BOOLEAN`, `creado_en TIMESTAMPTZ` | `id` PK local de autenticación; `UNIQUE(identificador_login)`; el servicio normaliza antes de persistir y compara siempre el mismo valor canónico. Rol cerrado `ESTUDIANTE`/`COORDINACION`/`ASESOR`; exactamente un rol; si `ESTUDIANTE`, `estudiante_id` requerido y `asesor_id` nulo; si `ASESOR`, `asesor_id` requerido y `estudiante_id` nulo; si `COORDINACION`, ambos nulos. `estudiante_id` y `asesor_id` FK opcionales a sus tablas de dominio y únicos, estableciendo vínculo 1:1. No FK a `identidad`, no `tipo` de dominio, y sin auto-registro público. Hash adaptativo de contraseña solamente; no se almacena contraseña en claro. |
| `sesion_usuario` | `id UUID`, `cuenta_id UUID`, `token_digest BYTEA`, `creada_en TIMESTAMPTZ`, `expira_en TIMESTAMPTZ`, `revocada_en TIMESTAMPTZ NULL` | `id` PK local de sesión; FK requerida a `cuenta_usuario`; `UNIQUE(token_digest)`; digest/verificador de un token aleatorio opaco, nunca token de cookie en claro ni secreto de cookie; fecha de expiración posterior a creación; revocación explícita y expiración comprobada en cada solicitud. No FK a `identidad` y no proyección externa. |

La relación cuenta–estudiante/asesor es opcional desde el registro de dominio (0..1 cuenta) y obligatoria desde una cuenta de esos roles (1 cuenta-persona); una cuenta de Coordinación no enlaza persona. Una cuenta puede mantener 0..N sesiones y cada sesión pertenece a exactamente una cuenta. Identificadores de cuenta son locales al subsistema técnico, no UUID compartidos del dominio. Aprovisionamiento se propone por Coordinación para estudiantes/asesores y mediante provisión controlada para Coordinación; es una suposición de proceso, no un flujo institucional verificado. No se crean credenciales predeterminadas ni datos personales reales.

Las contraseñas se almacenarían solo como hashes adaptativos seguros (preferencia documentada: Argon2id con parámetros vigentes recomendados por OWASP; nunca SHA-256 directo ni texto claro). Se propone sesión opaca validada en servidor, almacenando digest del token y vencimiento/revocación. El entorno conserva la clave API compartida de servicio exclusivamente en backend: no se inserta en bundles o activos del navegador y no sustituye login/rol, comprobación de ownership ni autorización por operación. El `password_hash`/digest son secretos derivados, no contraseña/cookie secret en claro. Referencias primarias: [OWASP Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html), [OWASP Session Management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html), [OWASP Authorization](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) y [FastAPI Security](https://fastapi.tiangolo.com/tutorial/security/).

## Cardinalidades y reglas

- Cada estudiante tiene una carrera de referencia; una carrera puede tener cero o muchos estudiantes.
- Cada cuenta Estudiante o Asesor enlaza exactamente un estudiante o asesor del dominio; cada persona tiene cero o una cuenta. Una cuenta de Coordinación no enlaza persona; ningún rol puede enlazar ambos tipos.
- Cada sesión pertenece exactamente a una cuenta; una cuenta puede tener cero o muchas sesiones activas/históricas. Revocar una sesión no revoca ni altera otras cuentas.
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
| `UNIQUE(cuenta_usuario.identificador_login)` | El valor persistido ya está normalizado; no existe una columna paralela (RD-13). |
| `UNIQUE(cuenta_usuario.estudiante_id) WHERE estudiante_id IS NOT NULL` | Una cuenta por estudiante; enlace limitado al rol Estudiante (RD-13). |
| `UNIQUE(cuenta_usuario.asesor_id) WHERE asesor_id IS NOT NULL` | Una cuenta por asesor; enlace limitado al rol Asesor (RD-13). |
| `UNIQUE(sesion_usuario.token_digest)` | No duplicar verificadores de sesión (RD-13). |
| `(sesion_usuario.cuenta_id, revocada_en, expira_en)` | Resolver sesiones vigentes por cuenta y rechazar expiradas/revocadas (RD-13). |

Las PK y restricciones únicas ya implican índices; no se agrega un índice por cada columna.
