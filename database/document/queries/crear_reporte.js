// Agrega un reporte mensual al expediente de Lucía.
// Idempotente por $addToSet: repetir la ejecución no duplica el mismo reporte.
const target = db.getSiblingDB('redresidencias');
target.expediente.updateOne(
  { pg_id: '10000000-0000-4000-8000-000000000701' },
  {
    $addToSet: {
      reportes: {
        id_reporte: 'reporte-lucia-2026-06',
        periodo: '2026-06',
        contenido: {
          resumen: 'Segundo corte de muestreo y análisis de laboratorio.',
          horas: NumberInt(44)
        },
        evaluaciones: []
      }
    }
  }
);
printjson(target.expediente.findOne(
  { pg_id: '10000000-0000-4000-8000-000000000701' },
  { _id: 0, reportes: { $elemMatch: { id_reporte: 'reporte-lucia-2026-06' } } }
));
