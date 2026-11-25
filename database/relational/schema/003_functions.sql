-- Primitiva transaccional de asignación (RD-03, RD-04, RD-05, RD-06).
-- Bloquea la fila del proyecto para serializar admisiones del mismo cupo.
-- Errores de dominio: RR001 cupo agotado, RR002 asignación activa duplicada,
-- RR003 proyecto inexistente/cerrado, RR004 estudiante o asesor inválido.

CREATE OR REPLACE FUNCTION fn_crear_asignacion(
    p_estudiante_id       UUID,
    p_proyecto_id         UUID,
    p_asesor_academico_id UUID,
    p_asesor_empresa_id   UUID DEFAULT NULL
) RETURNS UUID
LANGUAGE plpgsql
AS $$
DECLARE
    v_proyecto       RECORD;
    v_estudiante     RECORD;
    v_asesor         RECORD;
    v_ocupacion      BIGINT;
    v_asignacion_id  UUID := gen_random_uuid();
BEGIN
    SELECT id, estado, cupo, empresa_id
      INTO v_proyecto
      FROM proyecto_residencia
     WHERE id = p_proyecto_id
       FOR UPDATE;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Proyecto inexistente' USING ERRCODE = 'RR003';
    END IF;
    IF v_proyecto.estado <> 'ABIERTO' THEN
        RAISE EXCEPTION 'Proyecto cerrado a nuevas asignaciones' USING ERRCODE = 'RR003';
    END IF;

    SELECT id, estado
      INTO v_estudiante
      FROM estudiante
     WHERE id = p_estudiante_id;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Estudiante inexistente' USING ERRCODE = 'RR004';
    END IF;
    IF v_estudiante.estado <> 'ACTIVO' THEN
        RAISE EXCEPTION 'El estudiante no está activo' USING ERRCODE = 'RR004';
    END IF;

    SELECT id, tipo_asesor, empresa_id
      INTO v_asesor
      FROM asesor
     WHERE id = p_asesor_academico_id;

    IF NOT FOUND OR v_asesor.tipo_asesor <> 'ACADEMICO' THEN
        RAISE EXCEPTION 'Asesor académico inválido' USING ERRCODE = 'RR004';
    END IF;

    IF p_asesor_empresa_id IS NOT NULL THEN
        SELECT id, tipo_asesor, empresa_id
          INTO v_asesor
          FROM asesor
         WHERE id = p_asesor_empresa_id;

        IF NOT FOUND
           OR v_asesor.tipo_asesor <> 'EMPRESARIAL'
           OR v_asesor.empresa_id IS DISTINCT FROM v_proyecto.empresa_id THEN
            RAISE EXCEPTION 'Asesor empresarial inválido para la empresa del proyecto'
                USING ERRCODE = 'RR004';
        END IF;
    END IF;

    IF EXISTS (
        SELECT 1 FROM asignacion
         WHERE estudiante_id = p_estudiante_id
           AND estado = 'ACTIVA'
    ) THEN
        RAISE EXCEPTION 'El estudiante ya tiene una asignación activa'
            USING ERRCODE = 'RR002';
    END IF;

    SELECT count(*)
      INTO v_ocupacion
      FROM asignacion
     WHERE proyecto_id = p_proyecto_id
       AND estado = 'ACTIVA';

    IF v_ocupacion >= v_proyecto.cupo THEN
        RAISE EXCEPTION 'Cupo agotado para el proyecto' USING ERRCODE = 'RR001';
    END IF;

    BEGIN
        INSERT INTO identidad (id, tipo) VALUES (v_asignacion_id, 'ASIGNACION');
        INSERT INTO asignacion (
            id, estudiante_id, proyecto_id, asesor_academico_id,
            asesor_empresa_id, estado, fecha_asignacion
        ) VALUES (
            v_asignacion_id, p_estudiante_id, p_proyecto_id, p_asesor_academico_id,
            p_asesor_empresa_id, 'ACTIVA', CURRENT_DATE
        );
    EXCEPTION
        WHEN unique_violation THEN
            RAISE EXCEPTION 'El estudiante ya tiene una asignación activa'
                USING ERRCODE = 'RR002';
    END;

    RETURN v_asignacion_id;
END;
$$;
