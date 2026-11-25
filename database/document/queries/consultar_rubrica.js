// Consulta la versión de rúbrica aplicable a una empresa y carrera.
const target = db.getSiblingDB('redresidencias');
const catalogo = target.catalogo_rubricas.findOne(
  {
    pg_id: '10000000-0000-4000-8000-000000000401',
    versiones: {
      $elemMatch: {
        carrera_id: '10000000-0000-4000-8000-000000000101',
        version_rubrica: NumberInt(1)
      }
    }
  },
  { _id: 0, pg_id: 1, 'versiones.$': 1 }
);
printjson(catalogo);
