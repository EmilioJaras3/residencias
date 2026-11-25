// Semilla de grafo: identidades mínimas, etiquetas derivadas y relaciones.
// Idempotente con MERGE por entidad.id. No replica catálogos ni estado/cupo.
// Cada relación se resuelve con MATCH por id porque cypher-shell ejecuta
// cada sentencia por separado y las variables no persisten entre ellas.

// Estudiantes
MERGE (lucia:entidad {id: '10000000-0000-4000-8000-000000000201'}) SET lucia:estudiante;
MERGE (mateo:entidad {id: '10000000-0000-4000-8000-000000000202'}) SET mateo:estudiante;
MERGE (ana:entidad {id: '10000000-0000-4000-8000-000000000203'}) SET ana:estudiante:egresado;

// Proyectos
MERGE (seguimiento:entidad {id: '10000000-0000-4000-8000-000000000501'}) SET seguimiento:proyecto_residencia;
MERGE (monitoreo:entidad {id: '10000000-0000-4000-8000-000000000502'}) SET monitoreo:proyecto_residencia;
MERGE (cartografia:entidad {id: '10000000-0000-4000-8000-000000000503'}) SET cartografia:proyecto_residencia;

// Empresas
MERGE (horizonte:entidad {id: '10000000-0000-4000-8000-000000000401'}) SET horizonte:empresa;
MERGE (andina:entidad {id: '10000000-0000-4000-8000-000000000402'}) SET andina:empresa;

// Competencias
MERGE (sig:entidad {id: '10000000-0000-4000-8000-000000000601'}) SET sig:competencia;
MERGE (muestreo:entidad {id: '10000000-0000-4000-8000-000000000602'}) SET muestreo:competencia;
MERGE (teledeteccion:entidad {id: '10000000-0000-4000-8000-000000000603'}) SET teledeteccion:competencia;
MERGE (gestion:entidad {id: '10000000-0000-4000-8000-000000000604'}) SET gestion:competencia;

// Competencias de estudiantes
MATCH (a:entidad {id: '10000000-0000-4000-8000-000000000201'}), (b:entidad {id: '10000000-0000-4000-8000-000000000601'}) MERGE (a)-[:TIENE_COMPETENCIA]->(b);
MATCH (a:entidad {id: '10000000-0000-4000-8000-000000000201'}), (b:entidad {id: '10000000-0000-4000-8000-000000000602'}) MERGE (a)-[:TIENE_COMPETENCIA]->(b);
MATCH (a:entidad {id: '10000000-0000-4000-8000-000000000202'}), (b:entidad {id: '10000000-0000-4000-8000-000000000601'}) MERGE (a)-[:TIENE_COMPETENCIA]->(b);
MATCH (a:entidad {id: '10000000-0000-4000-8000-000000000202'}), (b:entidad {id: '10000000-0000-4000-8000-000000000602'}) MERGE (a)-[:TIENE_COMPETENCIA]->(b);
MATCH (a:entidad {id: '10000000-0000-4000-8000-000000000203'}), (b:entidad {id: '10000000-0000-4000-8000-000000000601'}) MERGE (a)-[:TIENE_COMPETENCIA]->(b);
MATCH (a:entidad {id: '10000000-0000-4000-8000-000000000203'}), (b:entidad {id: '10000000-0000-4000-8000-000000000603'}) MERGE (a)-[:TIENE_COMPETENCIA]->(b);

// Competencias requeridas por proyectos
MATCH (a:entidad {id: '10000000-0000-4000-8000-000000000501'}), (b:entidad {id: '10000000-0000-4000-8000-000000000601'}) MERGE (a)-[:REQUIERE_COMPETENCIA]->(b);
MATCH (a:entidad {id: '10000000-0000-4000-8000-000000000501'}), (b:entidad {id: '10000000-0000-4000-8000-000000000604'}) MERGE (a)-[:REQUIERE_COMPETENCIA]->(b);
MATCH (a:entidad {id: '10000000-0000-4000-8000-000000000502'}), (b:entidad {id: '10000000-0000-4000-8000-000000000601'}) MERGE (a)-[:REQUIERE_COMPETENCIA]->(b);
MATCH (a:entidad {id: '10000000-0000-4000-8000-000000000502'}), (b:entidad {id: '10000000-0000-4000-8000-000000000602'}) MERGE (a)-[:REQUIERE_COMPETENCIA]->(b);
MATCH (a:entidad {id: '10000000-0000-4000-8000-000000000503'}), (b:entidad {id: '10000000-0000-4000-8000-000000000601'}) MERGE (a)-[:REQUIERE_COMPETENCIA]->(b);
MATCH (a:entidad {id: '10000000-0000-4000-8000-000000000503'}), (b:entidad {id: '10000000-0000-4000-8000-000000000603'}) MERGE (a)-[:REQUIERE_COMPETENCIA]->(b);

// Contacto dirigido: Mateo -> Ana (egresada) -> Empresa Andina
MATCH (a:entidad {id: '10000000-0000-4000-8000-000000000202'}), (b:entidad {id: '10000000-0000-4000-8000-000000000203'}) MERGE (a)-[:CONOCE_EGRESADO]->(b);
MATCH (a:entidad {id: '10000000-0000-4000-8000-000000000203'}), (b:entidad {id: '10000000-0000-4000-8000-000000000402'}) MERGE (a)-[:VINCULADO_A]->(b);

// Proyección derivada desde PostgreSQL: empresa -> proyecto
MATCH (a:entidad {id: '10000000-0000-4000-8000-000000000401'}), (b:entidad {id: '10000000-0000-4000-8000-000000000501'}) MERGE (a)-[:OFRECE_PROYECTO]->(b);
MATCH (a:entidad {id: '10000000-0000-4000-8000-000000000401'}), (b:entidad {id: '10000000-0000-4000-8000-000000000503'}) MERGE (a)-[:OFRECE_PROYECTO]->(b);
MATCH (a:entidad {id: '10000000-0000-4000-8000-000000000402'}), (b:entidad {id: '10000000-0000-4000-8000-000000000502'}) MERGE (a)-[:OFRECE_PROYECTO]->(b);
