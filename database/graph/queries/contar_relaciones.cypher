// Conteo por tipo de relación.
MATCH ()-[r]->()
RETURN type(r) AS tipo, count(*) AS total
ORDER BY tipo;
