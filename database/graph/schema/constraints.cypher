// Restricciones de unicidad de identidad en Neo4j.
// La unicidad de pares por tipo de relación es una invariante de escritura (MERGE),
// no una restricción nativa adicional.
CREATE CONSTRAINT entidad_id_unique IF NOT EXISTS
FOR (e:entidad) REQUIRE e.id IS UNIQUE;
