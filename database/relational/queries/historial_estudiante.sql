-- Historial de asignaciones de un estudiante con proyecto y asesores.
-- Parámetro de ejemplo: Lucía (0201).
SELECT a.id,
       a.estado,
       a.fecha_asignacion,
       p.nombre AS proyecto,
       p.modalidad,
       e.nombre AS empresa,
       aa.nombre AS asesor_academico,
       ae.nombre AS asesor_empresarial
FROM asignacion a
JOIN proyecto_residencia p ON p.id = a.proyecto_id
JOIN empresa e ON e.id = p.empresa_id
JOIN asesor aa ON aa.id = a.asesor_academico_id
LEFT JOIN asesor ae ON ae.id = a.asesor_empresa_id
WHERE a.estudiante_id = '10000000-0000-4000-8000-000000000201'
ORDER BY a.fecha_asignacion DESC;
