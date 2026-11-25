# F4 — Evidencia de PostgreSQL

25 de noviembre de 2026 · PostgreSQL 16.13 · base `redresidencias`.

## Inspección de estructura y datos

Comando:

```powershell
$env:PYTHONUTF8='1'
.\.venv\Scripts\python.exe scripts\inspect_databases.py
```

Salida observada (fragmento PostgreSQL, código 0):

```text
== PostgreSQL ==
tablas: asesor, asignacion, carrera, competencia, cuenta_usuario, empresa, estudiante, identidad, outbox_events, proyecto_residencia, sesion_usuario
restricciones: {'CHECK': 81, 'FOREIGN KEY': 17, 'PRIMARY KEY': 11, 'UNIQUE': 5}
índices: asesor_pkey, asignacion_pkey, carrera_pkey, competencia_pkey, cuenta_usuario_pkey, empresa_pkey, estudiante_pkey, identidad_pkey, ix_asesor_empresa_tipo, ix_asignacion_proyecto_estado, ix_estudiante_carrera_estado, ix_outbox_aggregate, ix_outbox_status_available, ix_proyecto_empresa_estado_modalidad, ix_sesion_cuenta_vigencia, outbox_events_pkey, proyecto_residencia_pkey, sesion_usuario_pkey, uq_carrera_codigo, uq_competencia_codigo, uq_cuenta_login, uq_estudiante_matricula, uq_identidad_id_tipo, ux_asignacion_activa_estudiante, ux_cuenta_asesor, ux_cuenta_estudiante
fn_crear_asignacion: p_estudiante_id uuid, p_proyecto_id uuid, p_asesor_academico_id uuid, p_asesor_empresa_id uuid
identidad: {'ASESOR': 3, 'ASIGNACION': 2, 'CARRERA': 2, 'COMPETENCIA': 4, 'EMPRESA': 2, 'ESTUDIANTE': 3, 'PROYECTO_RESIDENCIA': 3}
asignacion: {'ACTIVA': 1, 'FINALIZADA': 1}
cupos:
  Cartografía de cobertura vegetal: cupo=1 ocupacion_activa=0
  Monitoreo de cuencas: cupo=2 ocupacion_activa=0
  Seguimiento de manantiales: cupo=2 ocupacion_activa=1
```

El conteo `CHECK: 81` incluye las restricciones `NOT NULL`, que `information_schema.table_constraints` reporta como CHECK en PostgreSQL 16. Las restricciones de dominio nombradas (`ck_*`) son 20.

## Qué demuestra esta salida

- Las 11 tablas existen: 8 de dominio (`carrera`, `empresa`, `competencia`, `estudiante`, `asesor`, `proyecto_residencia`, `asignacion`, `identidad`) y 3 técnicas (`cuenta_usuario`, `sesion_usuario`, `outbox_events`).
- Hay 17 claves foráneas y 11 primarias: toda entidad de dominio pasa por `identidad` y ninguna tabla queda sin PK.
- `ux_asignacion_activa_estudiante` es un índice único parcial que garantiza a nivel de motor **una sola asignación ACTIVA por estudiante** (RD-04), incluso si dos transacciones compiten.
- Los cupos sembrados son consistentes con las asignaciones: el proyecto cerrado tiene 1 ocupación activa, los abiertos tienen 0.
- `fn_crear_asignacion` existe con los cuatro parámetros previstos.

## Semilla determinista

Los UUID sembrados son los mismos que usan MongoDB y Neo4j:

| Entidad | UUID |
|---|---|
| Carrera Ambiental | `10000000-0000-4000-8000-000000000101` |
| Lucía Ramos (ACTIVO) | `10000000-0000-4000-8000-000000000201` |
| Mateo Silva (ACTIVO) | `10000000-0000-4000-8000-000000000202` |
| Ana Torres (EGRESADO) | `10000000-0000-4000-8000-000000000203` |
| Asesora académica | `10000000-0000-4000-8000-000000000301` |
| Asesor empresarial Horizonte | `10000000-0000-4000-8000-000000000302` |
| Asesora empresarial Andina | `10000000-0000-4000-8000-000000000303` |
| Empresa Horizonte | `10000000-0000-4000-8000-000000000401` |
| Empresa Andina | `10000000-0000-4000-8000-000000000402` |
| Proyecto Seguimiento (CERRADO) | `10000000-0000-4000-8000-000000000501` |
| Proyecto Monitoreo (ABIERTO) | `10000000-0000-4000-8000-000000000502` |
| Proyecto Cartografía (ABIERTO) | `10000000-0000-4000-8000-000000000503` |
| Competencia SIG | `10000000-0000-4000-8000-000000000601` |

## Reglas de dominio verificadas contra el motor

| Regla | Mecanismo | Prueba |
|---|---|---|
| RD-01 identidad tipada | `identidad.tipo` + FK compuesta `(id, tipo)` | `test_identidad_tipo_no_cruzado` |
| RD-02 matrícula única | `uq_estudiante_matricula` | `test_unique_matricula` |
| RD-03 cupo positivo | `ck_proyecto_cupo` | `test_check_cupo_positivo` |
| RD-04 una activa por estudiante | índice parcial `ux_asignacion_activa_estudiante` + `RR002` | `test_unicidad_parcial_asignacion_activa` |
| RD-05 cupo disponible | `fn_crear_asignacion` con `FOR UPDATE` | `test_cupo_agotado_en_funcion`, `test_concurrencia_ultimo_cupo` |
| RD-06 estudiante ACTIVO | `fn_crear_asignacion` | `test_estudiante_egresado_rechaza_asignacion` |
| RD-07 asesor académico | `fn_crear_asignacion` | cubierto por el flujo de creación |
| RD-08 asesor empresarial de la empresa | `fn_crear_asignacion` | `test_asesor_empresarial_de_otra_empresa_rechazado` |
| Proyecto abierto | `fn_crear_asignacion` | `test_proyecto_cerrado_rechaza_asignacion` |
| Outbox pendiente | `status` por defecto `pending` | `test_outbox_pendiente_por_defecto` |

**Resultado:** esquema, restricciones, función transaccional y semilla operativos; las reglas críticas se validan en el motor y no solo en la aplicación.
