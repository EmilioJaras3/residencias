// Validador estricto del catálogo de rúbricas versionadas.
// Ejecutar con mongosh dentro del contenedor; es idempotente (create o collMod).
const target = db.getSiblingDB('redresidencias');

const validator = {
  $jsonSchema: {
    bsonType: 'object',
    required: ['schema_version', 'pg_id', 'versiones'],
    additionalProperties: false,
    properties: {
      _id: { bsonType: 'objectId' },
      schema_version: { bsonType: 'int', enum: [1] },
      pg_id: {
        bsonType: 'string',
        pattern: '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
      },
      versiones: {
        bsonType: 'array',
        items: {
          bsonType: 'object',
          required: ['carrera_id', 'version_rubrica', 'criterios'],
          additionalProperties: false,
          properties: {
            carrera_id: {
              bsonType: 'string',
              pattern: '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
            },
            version_rubrica: { bsonType: 'int', minimum: 1 },
            criterios: {
              bsonType: 'array',
              minItems: 1,
              items: {
                bsonType: 'object',
                required: ['codigo_criterio', 'nombre', 'tipo_respuesta'],
                additionalProperties: false,
                properties: {
                  codigo_criterio: { bsonType: 'string', minLength: 1 },
                  nombre: { bsonType: 'string', minLength: 1 },
                  tipo_respuesta: {
                    bsonType: 'string',
                    enum: ['texto', 'numero', 'booleano']
                  },
                  obligatorio: { bsonType: 'bool' }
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

if (target.getCollectionInfos({ name: 'catalogo_rubricas' }).length === 0) {
  target.createCollection('catalogo_rubricas', options);
} else {
  target.runCommand({ collMod: 'catalogo_rubricas', ...options });
}

target.catalogo_rubricas.createIndex(
  { pg_id: 1 },
  { unique: true, name: 'ux_catalogo_rubricas_pg_id' }
);

print('catalogo_rubricas: validador e índice listos');
