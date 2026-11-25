// Elimina el reporte de ejemplo creado por crear_reporte.js.
const target = db.getSiblingDB('redresidencias');
const result = target.expediente.updateOne(
  { pg_id: '10000000-0000-4000-8000-000000000701' },
  { $pull: { reportes: { id_reporte: 'reporte-lucia-2026-06' } } }
);
printjson({ matchedCount: result.matchedCount, modifiedCount: result.modifiedCount });
