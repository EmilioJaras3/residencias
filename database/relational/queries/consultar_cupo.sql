-- Consulta de cupo: ocupación activa frente a capacidad oficial.
-- Parámetro de ejemplo: proyecto 0502 (Monitoreo de cuencas).
SELECT p.id,
       p.nombre,
       p.cupo,
       count(a.id) FILTER (WHERE a.estado = 'ACTIVA') AS ocupacion_activa,
       p.cupo - count(a.id) FILTER (WHERE a.estado = 'ACTIVA') AS cupo_disponible,
       p.estado
FROM proyecto_residencia p
LEFT JOIN asignacion a ON a.proyecto_id = p.id
WHERE p.id = '10000000-0000-4000-8000-000000000502'
GROUP BY p.id, p.nombre, p.cupo, p.estado;
