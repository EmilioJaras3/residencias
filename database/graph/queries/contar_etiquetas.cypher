// Conteo por etiqueta. La etiqueta común `entidad` aparece en todos los nodos.
MATCH (n)
UNWIND labels(n) AS etiqueta
RETURN etiqueta, count(*) AS total
ORDER BY etiqueta;
