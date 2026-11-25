# Modelo conceptual común

Modelo del dominio independiente del motor. PostgreSQL conserva identidad y estado oficiales; MongoDB, el contenido flexible del expediente; Neo4j, las relaciones de competencias y contacto. Los casos sintéticos R-01, D-01, G-01 e I-01 de E1 se recorren sin convertir un motor en copia completa de los otros.

## Entidades y relaciones

```mermaid
erDiagram
    CARRERA ||..o{ ESTUDIANTE : referencia
    EMPRESA ||..o{ PROYECTO_RESIDENCIA : recibe
    ESTUDIANTE ||..o{ ASIGNACION : obtiene
    PROYECTO_RESIDENCIA ||..o{ ASIGNACION : ofrece_cupo
    ASESOR ||..o{ ASIGNACION : asesora_academicamente
    ASESOR |o..o{ ASIGNACION : asesora_por_empresa
    EMPRESA |o..o{ ASESOR : registra_asesor_empresarial
    ASIGNACION ||--o| EXPEDIENTE : tiene
    EXPEDIENTE ||--o{ REPORTE : contiene
    REPORTE ||--o{ EVALUACION : registra
    ASESOR ||..o{ EVALUACION : realiza
    EMPRESA ||--o{ RUBRICA : contextualiza
    CARRERA ||--o{ RUBRICA : contextualiza
    RUBRICA ||..o{ EVALUACION : fija_criterios
    ESTUDIANTE }o..o{ COMPETENCIA : tiene
    PROYECTO_RESIDENCIA }o..o{ COMPETENCIA : requiere
    ESTUDIANTE }o..o{ ESTUDIANTE : conoce_como_egresado
    ESTUDIANTE }o..o{ EMPRESA : se_vincula_como_egresado
    CUENTA_USUARIO |o..o| ESTUDIANTE : cuenta_de
    CUENTA_USUARIO |o..o| ASESOR : cuenta_de
    CUENTA_USUARIO ||--o{ SESION_USUARIO : mantiene
```

Cada asignación corresponde a exactamente un estudiante y un proyecto. Requiere un asesor académico y puede tener cero o un asesor empresarial. Cada asignación puede tener a lo sumo un expediente. Cada reporte pertenece a un expediente y puede incluir evaluaciones; cada evaluación remite a un asesor autorizado y a una versión inmutable de rúbrica (`RUBRICA` en el diagrama). La relación dirigida `conoce_como_egresado` tiene como destino a una persona cuyo estado oficial es `EGRESADO`; el vínculo hacia la empresa parte de un egresado. Ninguno crea otra identidad.

## Supuestos explícitos

- Un estudiante tiene una carrera de referencia. Una empresa receptora recibe proyectos de cualquiera de las dos modalidades: `RESIDENCIA` y `SERVICIO_SOCIAL` (**supuesto E2**).
- Un proyecto tiene estado `ABIERTO` o `CERRADO`; cerrar impide nuevas asignaciones, no altera el historial. Tiene cupo positivo.
- El cupo cuenta solo asignaciones `ACTIVA`. `FINALIZADA` y `CANCELADA` liberan ocupación, pero permanecen en el historial.
- Una persona puede tener como máximo una asignación activa. Cada asignación requiere asesor académico; el asesor de empresa es opcional y, si se informa, coincide con la empresa receptora (**supuesto E2**).
- Un proyecto puede existir en el catálogo sin competencias registradas. Solo es candidato a recomendación si comparte al menos una competencia registrada con el estudiante.
- Cada asignación tiene cero o un expediente. El expediente contiene reportes mensuales con evaluaciones y referencias de rúbrica; la forma documental se precisa en `documental.md`.
- `egresado` es el estado de un estudiante. En Neo4j es una etiqueta adicional del mismo UUID, no un nuevo tipo de identidad.

`identidad` es un registro técnico compartido por tipos relacionales, no una entidad del negocio. `CUENTA_USUARIO` y `SESION_USUARIO` también son entidades técnicas de autenticación, no entidades de dominio: solo existen en PostgreSQL y no se agregan a `identidad`, ni se proyectan a MongoDB o Neo4j. Una cuenta tiene exactamente uno de los roles cerrados `ESTUDIANTE`, `COORDINACION` o `ASESOR`; cuentas Estudiante/Asesor se vinculan 1:1 a su registro de dominio, y Coordinación no tiene FK a persona. Una cuenta puede tener cero o varias sesiones revocables; toda sesión pertenece a una sola cuenta. Las cuentas/sesiones no reutilizan ni representan UUID de dominio (RD-13). La autorización por rol, operación y ownership es server-side y se valida en cada solicitud (RD-14). Competencias de estudiantes/proyectos son relaciones de Neo4j; asignaciones y estados oficiales siguen siendo de PostgreSQL.
