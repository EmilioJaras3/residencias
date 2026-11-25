// Ruta de contacto más corta: solo CONOCE_EGRESADO y VINCULADO_A, en dirección.
// No usa OFRECE_PROYECTO, TIENE_COMPETENCIA ni REQUIERE_COMPETENCIA.
MATCH (inicio:estudiante {id: $estudiante_id}), (fin:empresa {id: $empresa_id})
MATCH ruta = shortestPath((inicio)-[:CONOCE_EGRESADO|VINCULADO_A*]->(fin))
RETURN [n IN nodes(ruta) | n.id] AS nodos, length(ruta) AS saltos;
