// Consulta de expediente por asignación canónica.
const target = db.getSiblingDB('redresidencias');
const expediente = target.expediente.findOne(
  { pg_id: '10000000-0000-4000-8000-000000000701' },
  { _id: 0, schema_version: 1, pg_id: 1, reportes: 1 }
);
printjson(expediente);
