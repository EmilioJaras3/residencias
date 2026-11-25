-- RedResidencias UPCH — esquema relacional PostgreSQL 16
-- Fuente de verdad de identidad, catálogo, estado de asignación y outbox.
-- Idempotente: CREATE ... IF NOT EXISTS. Los nombres de restricciones se usan en pruebas.

BEGIN;

CREATE TABLE IF NOT EXISTS identidad (
    id          UUID PRIMARY KEY,
    tipo        VARCHAR(24) NOT NULL,
    creado_en   TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT ck_identidad_tipo CHECK (tipo IN (
        'CARRERA', 'ESTUDIANTE', 'ASESOR', 'EMPRESA',
        'PROYECTO_RESIDENCIA', 'ASIGNACION', 'COMPETENCIA'
    )),
    CONSTRAINT uq_identidad_id_tipo UNIQUE (id, tipo)
);

CREATE TABLE IF NOT EXISTS carrera (
    id          UUID PRIMARY KEY,
    tipo        VARCHAR(24) NOT NULL DEFAULT 'CARRERA',
    codigo      VARCHAR(24) NOT NULL,
    nombre      VARCHAR(120) NOT NULL,
    activa      BOOLEAN NOT NULL DEFAULT TRUE,
    CONSTRAINT ck_carrera_tipo CHECK (tipo = 'CARRERA'),
    CONSTRAINT uq_carrera_codigo UNIQUE (codigo),
    CONSTRAINT fk_carrera_identidad FOREIGN KEY (id, tipo)
        REFERENCES identidad (id, tipo)
);

CREATE TABLE IF NOT EXISTS empresa (
    id          UUID PRIMARY KEY,
    tipo        VARCHAR(24) NOT NULL DEFAULT 'EMPRESA',
    nombre      VARCHAR(160) NOT NULL,
    activa      BOOLEAN NOT NULL DEFAULT TRUE,
    CONSTRAINT ck_empresa_tipo CHECK (tipo = 'EMPRESA'),
    CONSTRAINT fk_empresa_identidad FOREIGN KEY (id, tipo)
        REFERENCES identidad (id, tipo)
);

CREATE TABLE IF NOT EXISTS competencia (
    id          UUID PRIMARY KEY,
    tipo        VARCHAR(24) NOT NULL DEFAULT 'COMPETENCIA',
    codigo      VARCHAR(64) NOT NULL,
    nombre      VARCHAR(120) NOT NULL,
    activa      BOOLEAN NOT NULL DEFAULT TRUE,
    CONSTRAINT ck_competencia_tipo CHECK (tipo = 'COMPETENCIA'),
    CONSTRAINT uq_competencia_codigo UNIQUE (codigo),
    CONSTRAINT fk_competencia_identidad FOREIGN KEY (id, tipo)
        REFERENCES identidad (id, tipo)
);

CREATE TABLE IF NOT EXISTS estudiante (
    id          UUID PRIMARY KEY,
    tipo        VARCHAR(24) NOT NULL DEFAULT 'ESTUDIANTE',
    matricula   VARCHAR(32) NOT NULL,
    nombre      VARCHAR(120) NOT NULL,
    carrera_id  UUID NOT NULL,
    estado      VARCHAR(12) NOT NULL,
    CONSTRAINT ck_estudiante_tipo CHECK (tipo = 'ESTUDIANTE'),
    CONSTRAINT ck_estudiante_estado CHECK (estado IN ('ACTIVO', 'EGRESADO')),
    CONSTRAINT uq_estudiante_matricula UNIQUE (matricula),
    CONSTRAINT fk_estudiante_identidad FOREIGN KEY (id, tipo)
        REFERENCES identidad (id, tipo),
    CONSTRAINT fk_estudiante_carrera FOREIGN KEY (carrera_id)
        REFERENCES carrera (id)
);

CREATE TABLE IF NOT EXISTS asesor (
    id          UUID PRIMARY KEY,
    tipo        VARCHAR(24) NOT NULL DEFAULT 'ASESOR',
    nombre      VARCHAR(120) NOT NULL,
    tipo_asesor VARCHAR(16) NOT NULL,
    empresa_id  UUID,
    CONSTRAINT ck_asesor_tipo CHECK (tipo = 'ASESOR'),
    CONSTRAINT ck_asesor_tipo_asesor CHECK (tipo_asesor IN ('ACADEMICO', 'EMPRESARIAL')),
    CONSTRAINT ck_asesor_empresa CHECK (
        (tipo_asesor = 'ACADEMICO' AND empresa_id IS NULL) OR
        (tipo_asesor = 'EMPRESARIAL' AND empresa_id IS NOT NULL)
    ),
    CONSTRAINT fk_asesor_identidad FOREIGN KEY (id, tipo)
        REFERENCES identidad (id, tipo),
    CONSTRAINT fk_asesor_empresa FOREIGN KEY (empresa_id)
        REFERENCES empresa (id)
);

CREATE TABLE IF NOT EXISTS proyecto_residencia (
    id          UUID PRIMARY KEY,
    tipo        VARCHAR(24) NOT NULL DEFAULT 'PROYECTO_RESIDENCIA',
    nombre      VARCHAR(160) NOT NULL,
    modalidad   VARCHAR(20) NOT NULL,
    cupo        INTEGER NOT NULL,
    empresa_id  UUID NOT NULL,
    estado      VARCHAR(12) NOT NULL,
    CONSTRAINT ck_proyecto_tipo CHECK (tipo = 'PROYECTO_RESIDENCIA'),
    CONSTRAINT ck_proyecto_modalidad CHECK (modalidad IN ('RESIDENCIA', 'SERVICIO_SOCIAL')),
    CONSTRAINT ck_proyecto_cupo CHECK (cupo > 0),
    CONSTRAINT ck_proyecto_estado CHECK (estado IN ('ABIERTO', 'CERRADO')),
    CONSTRAINT fk_proyecto_identidad FOREIGN KEY (id, tipo)
        REFERENCES identidad (id, tipo),
    CONSTRAINT fk_proyecto_empresa FOREIGN KEY (empresa_id)
        REFERENCES empresa (id)
);

CREATE TABLE IF NOT EXISTS asignacion (
    id                   UUID PRIMARY KEY,
    tipo                 VARCHAR(24) NOT NULL DEFAULT 'ASIGNACION',
    estudiante_id        UUID NOT NULL,
    proyecto_id          UUID NOT NULL,
    asesor_academico_id  UUID NOT NULL,
    asesor_empresa_id    UUID,
    estado               VARCHAR(12) NOT NULL,
    fecha_asignacion     DATE NOT NULL,
    CONSTRAINT ck_asignacion_tipo CHECK (tipo = 'ASIGNACION'),
    CONSTRAINT ck_asignacion_estado CHECK (estado IN ('ACTIVA', 'FINALIZADA', 'CANCELADA')),
    CONSTRAINT fk_asignacion_identidad FOREIGN KEY (id, tipo)
        REFERENCES identidad (id, tipo),
    CONSTRAINT fk_asignacion_estudiante FOREIGN KEY (estudiante_id)
        REFERENCES estudiante (id),
    CONSTRAINT fk_asignacion_proyecto FOREIGN KEY (proyecto_id)
        REFERENCES proyecto_residencia (id),
    CONSTRAINT fk_asignacion_asesor_academico FOREIGN KEY (asesor_academico_id)
        REFERENCES asesor (id),
    CONSTRAINT fk_asignacion_asesor_empresa FOREIGN KEY (asesor_empresa_id)
        REFERENCES asesor (id)
);

-- Tablas técnicas de autenticación: no forman parte de identidad ni se proyectan.
CREATE TABLE IF NOT EXISTS cuenta_usuario (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    identificador_login VARCHAR(120) NOT NULL,
    password_hash       TEXT NOT NULL,
    rol                 VARCHAR(16) NOT NULL,
    estudiante_id       UUID,
    asesor_id           UUID,
    activa              BOOLEAN NOT NULL DEFAULT TRUE,
    creado_en           TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT ck_cuenta_rol CHECK (rol IN ('ESTUDIANTE', 'COORDINACION', 'ASESOR')),
    CONSTRAINT ck_cuenta_vinculo CHECK (
        (rol = 'ESTUDIANTE' AND estudiante_id IS NOT NULL AND asesor_id IS NULL) OR
        (rol = 'ASESOR' AND asesor_id IS NOT NULL AND estudiante_id IS NULL) OR
        (rol = 'COORDINACION' AND estudiante_id IS NULL AND asesor_id IS NULL)
    ),
    CONSTRAINT uq_cuenta_login UNIQUE (identificador_login),
    CONSTRAINT fk_cuenta_estudiante FOREIGN KEY (estudiante_id)
        REFERENCES estudiante (id),
    CONSTRAINT fk_cuenta_asesor FOREIGN KEY (asesor_id)
        REFERENCES asesor (id)
);

CREATE TABLE IF NOT EXISTS sesion_usuario (
    id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    cuenta_id    UUID NOT NULL,
    token_digest BYTEA NOT NULL,
    creada_en    TIMESTAMPTZ NOT NULL DEFAULT now(),
    expira_en    TIMESTAMPTZ NOT NULL,
    revocada_en  TIMESTAMPTZ,
    CONSTRAINT ck_sesion_vigencia CHECK (expira_en > creada_en),
    CONSTRAINT fk_sesion_cuenta FOREIGN KEY (cuenta_id)
        REFERENCES cuenta_usuario (id) ON DELETE CASCADE
);

-- Outbox transaccional: la entidad autoritativa y el evento se escriben juntos.
CREATE TABLE IF NOT EXISTS outbox_events (
    id             UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_type     VARCHAR(64) NOT NULL,
    aggregate_type VARCHAR(32) NOT NULL,
    aggregate_id   UUID NOT NULL,
    payload        JSONB NOT NULL,
    status         VARCHAR(16) NOT NULL DEFAULT 'pending',
    attempts       INTEGER NOT NULL DEFAULT 0,
    last_error     TEXT,
    available_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    created_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    processed_at   TIMESTAMPTZ,
    CONSTRAINT ck_outbox_status CHECK (status IN ('pending', 'processing', 'processed', 'failed')),
    CONSTRAINT ck_outbox_attempts CHECK (attempts >= 0)
);

COMMIT;
