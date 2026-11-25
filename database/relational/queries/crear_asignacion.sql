-- Ejemplo de llamada a la primitiva transaccional.
-- La función bloquea el proyecto, valida estados, cupo y unicidad activa.
-- Un fallo de validación revierte toda la llamada (no deja asignación parcial).
SELECT fn_crear_asignacion(
    '10000000-0000-4000-8000-000000000202', -- Mateo Silva (ACTIVO)
    '10000000-0000-4000-8000-000000000502', -- Monitoreo de cuencas (ABIERTO, cupo 2)
    '10000000-0000-4000-8000-000000000301', -- Dra. Elena Vega (ACADEMICO)
    '10000000-0000-4000-8000-000000000303'  -- Marta León (EMPRESARIAL, Andina)
);
