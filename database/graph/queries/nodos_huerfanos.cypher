// Nodos sin identidad canónica: sin etiqueta entidad o sin id.
MATCH (n)
WHERE NOT n:entidad OR n.id IS NULL
RETURN elementId(n) AS interno, labels(n) AS etiquetas, n.id AS id
ORDER BY interno;
