// Validador estricto de la colección expediente.
// Ejecutar con mongosh dentro del contenedor; es idempotente (create o collMod).
const target = db.getSiblingDB('redresidencias');

const validator = {
  $jsonSchema: {
    bsonType: 'object',
    required: ['schema_version', 'pg_id', 'reportes'],
    additionalProperties: false,
    properties: {
      _id: { bsonType: 'objectId' },
      schema_version: { bsonType: 'int', enum: [1] },
      pg_id: {
        bsonType: 'string',
        pattern: '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
      },
      reportes: {
        bsonType: 'array',
        items: {
          bsonType: 'object',
          required: ['id_reporte', 'periodo', 'contenido', 'evaluaciones'],
          additionalProperties: false,
          properties: {
            id_reporte: { bsonType: 'string', minLength: 1 },
            periodo: { bsonType: 'string', pattern: '^[0-9]{4}-(0[1-9]|1[0-2])$' },
            contenido: { bsonType: 'object' },
            evaluaciones: {
              bsonType: 'array',
              items: {
                bsonType: 'object',
                required: ['id_evaluacion', 'asesor_id', 'rubrica_ref', 'respuestas'],
                additionalProperties: false,
                properties: {
                  id_evaluacion: { bsonType: 'string', minLength: 1 },
                  asesor_id: {
                    bsonType: 'string',
                    pattern: '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
                  },
                  rubrica_ref: {
                    bsonType: 'object',
                    required: ['empresa_id', 'carrera_id', 'version_rubrica'],
                    additionalProperties: false,
                    properties: {
                      empresa_id: {
                        bsonType: 'string',
                        pattern: '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
                      },
                      carrera_id: {
                        bsonType: 'string',
                        pattern: '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
                      },
                      version_rubrica: { bsonType: 'int', minimum: 1 }
                    }
                  },
                  respuestas: {
                    bsonType: 'array',
                    minItems: 1,
                    items: {
                      bsonType: 'object',
                      required: ['codigo_criterio', 'valor'],
                      additionalProperties: false,
                      properties: {
                        codigo_criterio: { bsonType: 'string', minLength: 1 },
                        valor: { bsonType: ['string', 'int', 'long', 'double', 'bool'] },
                        comentario: { bsonType: 'string' }
                      }
                    }
                  }
                }
              }
            }
          }
        }
      }
    }
  }
};

const options = {
  validator,
  validationLevel: 'strict',
  validationAction: 'error'
};

if (target.getCollectionInfos({ name: 'expediente' }).length === 0) {
  target.createCollection('expediente', options);
} else {
  target.runCommand({ collMod: 'expediente', ...options });
}

target.expediente.createIndex(
  { pg_id: 1 },
  { unique: true, name: 'ux_expediente_pg_id' }
);

print('expediente: validador e índice listos');
