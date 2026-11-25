// Recomendación por intersección de competencias.
// Devuelve todos los proyectos con al menos una coincidencia; PostgreSQL
// confirma después que el proyecto esté ABIERTO y el estudiante ACTIVO.
MATCH (e:estudiante {id: $estudiante_id})-[:TIENE_COMPETENCIA]->(c:competencia)
      <-[:REQUIERE_COMPETENCIA]-(p:proyecto_residencia)
WITH p, count(DISTINCT c) AS coincidencias, collect(DISTINCT c.id) AS competencias
RETURN p.id AS proyecto_id, coincidencias, competencias
ORDER BY coincidencias DESC, proyecto_id ASC;
