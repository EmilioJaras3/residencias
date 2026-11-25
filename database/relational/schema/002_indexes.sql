-- Índices justificados por consultas y reglas de dominio.
-- Las PK y UNIQUE ya crean sus propios índices; aquí solo se agregan los necesarios.

BEGIN;

-- Listar estudiantes por carrera y filtrar activos/egresados.
CREATE INDEX IF NOT EXISTS ix_estudiante_carrera_estado
    ON estudiante (carrera_id, estado);

-- Encontrar asesores empresariales de una empresa y validar rol.
CREATE INDEX IF NOT EXISTS ix_asesor_empresa_tipo
    ON asesor (empresa_id, tipo_asesor);

-- Filtrar proyectos de una empresa por estado y modalidad.
CREATE INDEX IF NOT EXISTS ix_proyecto_empresa_estado_modalidad
    ON proyecto_residencia (empresa_id, estado, modalidad);

-- RD-04: máximo una asignación ACTIVA por estudiante, incluso en carreras distintas.
CREATE UNIQUE INDEX IF NOT EXISTS ux_asignacion_activa_estudiante
    ON asignacion (estudiante_id)
    WHERE estado = 'ACTIVA';

-- Contar ocupación de cupo y consultar historial por proyecto.
CREATE INDEX IF NOT EXISTS ix_asignacion_proyecto_estado
    ON asignacion (proyecto_id, estado);

-- Una cuenta por estudiante y una por asesor (RD-13).
CREATE UNIQUE INDEX IF NOT EXISTS ux_cuenta_estudiante
    ON cuenta_usuario (estudiante_id)
    WHERE estudiante_id IS NOT NULL;

CREATE UNIQUE INDEX IF NOT EXISTS ux_cuenta_asesor
    ON cuenta_usuario (asesor_id)
    WHERE asesor_id IS NOT NULL;

-- Resolver sesiones vigentes por cuenta y rechazar expiradas/revocadas.
CREATE INDEX IF NOT EXISTS ix_sesion_cuenta_vigencia
    ON sesion_usuario (cuenta_id, revocada_en, expira_en);

-- Despachador de outbox: pendientes disponibles por antigüedad.
CREATE INDEX IF NOT EXISTS ix_outbox_status_available
    ON outbox_events (status, available_at);

-- Diagnóstico y búsqueda de eventos por agregado.
CREATE INDEX IF NOT EXISTS ix_outbox_aggregate
    ON outbox_events (aggregate_type, aggregate_id);

COMMIT;
