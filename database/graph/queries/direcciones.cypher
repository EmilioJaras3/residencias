// Dirección observada por tipo de relación. Se usa para verificar que cada
// arista respeta el modelo: estudiante→competencia, proyecto→competencia,
// estudiante→egresado, egresado→empresa, empresa→proyecto.
MATCH (a)-[r]->(b)
RETURN type(r) AS tipo,
       labels(a) AS origen,
       labels(b) AS destino,
       count(*) AS total
ORDER BY tipo, total DESC;
