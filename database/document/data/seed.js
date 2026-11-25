// Semilla documental: expedientes y catálogo de rúbricas.
// Idempotente por pg_id (upsert). Los IDs de PostgreSQL son la referencia canónica.
const target = db.getSiblingDB('redresidencias');

target.catalogo_rubricas.updateOne(
  { pg_id: '10000000-0000-4000-8000-000000000401' },
  {
    $set: {
      schema_version: NumberInt(1),
      pg_id: '10000000-0000-4000-8000-000000000401',
      versiones: [
        {
          carrera_id: '10000000-0000-4000-8000-000000000101',
          version_rubrica: NumberInt(1),
          criterios: [
            {
              codigo_criterio: 'metodo_ambiental',
              nombre: 'Pertinencia del método ambiental',
              tipo_respuesta: 'texto',
              obligatorio: true
            },
            {
              codigo_criterio: 'seguridad_campo',
              nombre: 'Seguridad de campo',
              tipo_respuesta: 'booleano',
              obligatorio: true
            }
          ]
        }
      ]
    }
  },
  { upsert: true }
);

target.catalogo_rubricas.updateOne(
  { pg_id: '10000000-0000-4000-8000-000000000402' },
  {
    $set: {
      schema_version: NumberInt(1),
      pg_id: '10000000-0000-4000-8000-000000000402',
      versiones: [
        {
          carrera_id: '10000000-0000-4000-8000-000000000101',
          version_rubrica: NumberInt(1),
          criterios: [
            {
              codigo_criterio: 'calidad_datos',
              nombre: 'Calidad de los datos de monitoreo',
              tipo_respuesta: 'numero',
              obligatorio: true
            },
            {
              codigo_criterio: 'cobertura_espacial',
              nombre: 'Cobertura espacial del levantamiento',
              tipo_respuesta: 'texto',
              obligatorio: true
            }
          ]
        }
      ]
    }
  },
  { upsert: true }
);

target.expediente.updateOne(
  { pg_id: '10000000-0000-4000-8000-000000000701' },
  {
    $set: {
      schema_version: NumberInt(1),
      pg_id: '10000000-0000-4000-8000-000000000701',
      reportes: [
        {
          id_reporte: 'reporte-lucia-2026-05',
          periodo: '2026-05',
          contenido: {
            resumen: 'Avance de seguimiento de manantiales en la cuenca alta.',
            horas: NumberInt(48)
          },
          evaluaciones: [
            {
              id_evaluacion: 'evaluacion-lucia-2026-05',
              asesor_id: '10000000-0000-4000-8000-000000000301',
              rubrica_ref: {
                empresa_id: '10000000-0000-4000-8000-000000000401',
                carrera_id: '10000000-0000-4000-8000-000000000101',
                version_rubrica: NumberInt(1)
              },
              respuestas: [
                {
                  codigo_criterio: 'metodo_ambiental',
                  valor: 'Método pertinente para el sitio y replicable.'
                },
                {
                  codigo_criterio: 'seguridad_campo',
                  valor: true
                }
              ]
            }
          ]
        }
      ]
    }
  },
  { upsert: true }
);

target.expediente.updateOne(
  { pg_id: '10000000-0000-4000-8000-000000000702' },
  {
    $set: {
      schema_version: NumberInt(1),
      pg_id: '10000000-0000-4000-8000-000000000702',
      reportes: [
        {
          id_reporte: 'reporte-ana-2025-09',
          periodo: '2025-09',
          contenido: {
            resumen: 'Cierre de cartografía de cobertura vegetal.',
            horas: NumberInt(40)
          },
          evaluaciones: [
            {
              id_evaluacion: 'evaluacion-ana-2025-09',
              asesor_id: '10000000-0000-4000-8000-000000000301',
              rubrica_ref: {
                empresa_id: '10000000-0000-4000-8000-000000000401',
                carrera_id: '10000000-0000-4000-8000-000000000101',
                version_rubrica: NumberInt(1)
              },
              respuestas: [
                {
                  codigo_criterio: 'metodo_ambiental',
                  valor: 'Producto cartográfico validado en campo.'
                },
                {
                  codigo_criterio: 'seguridad_campo',
                  valor: true
                }
              ]
            }
          ]
        }
      ]
    }
  },
  { upsert: true }
);

print('documental: catálogo y expedientes sembrados');
