# Modelo documental de MongoDB

MongoDB conserva el contenido flexible del expediente de residencia: reportes mensuales y sus evaluaciones. PostgreSQL sigue siendo la fuente de verdad para identidades y datos oficiales; las referencias documentales no crean copias ni sustituyen esos registros.

## Colecciones y límites de propiedad

| Colección | Identidad canónica | Contenido propio | Cardinalidad y uso |
|---|---|---|---|
| `expediente` | `pg_id`, igual a `asignacion.id` de PostgreSQL | Reportes mensuales y evaluaciones anidados | Cero o un documento por asignación. `reportes` puede estar vacío. |
| `catalogo_rubricas` | `pg_id`, igual a `empresa.id` de PostgreSQL | Versiones de rúbrica por carrera y sus criterios | Cero o un documento por empresa; cada versión publicada se conserva inmutable. |

No se agrega una colección para reportes o evaluaciones: su ciclo de lectura pertenece al expediente, y anidarlos mantiene juntos el reporte mensual y sus evaluaciones. El catálogo separa las definiciones variables de rúbricas del contenido evaluado. No se copian nombres, estados ni capacidades oficiales.

## Identidad, referencias y reglas

- Los identificadores oficiales son UUID canónicos de PostgreSQL, serializados como cadenas hexadecimales minúsculas con guiones. En `expediente`, `pg_id` es `asignacion.id`; PostgreSQL resuelve desde esa asignación los identificadores de estudiante, carrera, empresa y proyecto, que no se duplican en MongoDB. En `catalogo_rubricas`, `pg_id` es `empresa.id`.
- `id_reporte` e `id_evaluacion` son cadenas opacas internas de MongoDB, no UUID oficiales ni referencias entre motores. Cada una es única bajo su propietario inmediato: `id_reporte` dentro del expediente e `id_evaluacion` dentro del reporte; la aplicación valida esa unicidad. Cada evaluación referencia al asesor mediante `asesor_id` y a la rúbrica mediante `rubrica_ref.empresa_id`, `rubrica_ref.carrera_id` y `rubrica_ref.version_rubrica`.
- La combinación empresa, carrera y versión selecciona una definición inmutable. No se guarda una copia completa de la rúbrica dentro de cada evaluación: la versión preservada en el catálogo permite interpretar respuestas históricas sin cambiar su significado. Antes de aceptar una evaluación, el servicio verifica que la empresa y carrera de la referencia correspondan a la asignación oficial de PostgreSQL; los cambios posteriores del catálogo no sobrescriben ni reinterpretan su clave histórica.
- La unicidad de `pg_id` se respalda con un índice único en cada colección. La unicidad de `periodo` dentro de un expediente (un reporte por mes) es una regla de servicio; `$jsonSchema` no garantiza unicidad de valores dentro de arreglos ni existencia de referencias en PostgreSQL.
- El servicio resuelve y autoriza las referencias y rechaza códigos repetidos en `respuestas`. Las versiones publicadas del catálogo no se editan: un cambio crea otra `version_rubrica`.
- Una referencia inexistente, corrupta o no consultable no se completa con datos inferidos. La vista distingue ausencia confirmada de fuente no disponible (RD-12).

## Validadores de diseño

Los siguientes fragmentos muestran validación estructural de MongoDB mediante `$jsonSchema`; son diseños documentales, no comandos ni validadores aplicados. `schema_version` identifica la forma del documento (aquí, versión `1`) y no la versión de rúbrica. `_id` se permite como campo administrado por MongoDB. Los campos de contenido flexible del reporte pueden evolucionar sin convertir MongoDB en propietario de atributos oficiales.

El diseño prevé una segunda validación mediante JSON Schema en el servicio, derivada de la versión inmutable de la rúbrica ya resuelta. Tras comprobar que no hay códigos repetidos, se valida una vista temporal `codigo_criterio → valor`: `properties` define el tipo de cada criterio (`texto` → `string`, `numero` → `number`, `booleano` → `boolean`), `required` lista los criterios marcados como obligatorios y `additionalProperties: false` rechaza códigos ajenos a la variante. Por ejemplo, en la versión mostrada son obligatorios `metodo_ambiental` (texto) y `seguridad_campo` (booleano). Esta vista no se guarda; no se aplica un validador en esta fase.

### `expediente`

```json
{
  "$jsonSchema": {
    "bsonType": "object",
    "required": [
      "schema_version",
      "pg_id",
      "reportes"
    ],
    "additionalProperties": false,
    "properties": {
      "_id": { "bsonType": "objectId" },
      "schema_version": { "bsonType": "int", "enum": [1] },
      "pg_id": { "bsonType": "string", "pattern": "^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$" },
      "reportes": {
        "bsonType": "array",
        "items": {
          "bsonType": "object",
          "required": ["id_reporte", "periodo", "contenido", "evaluaciones"],
          "additionalProperties": false,
          "properties": {
            "id_reporte": { "bsonType": "string", "minLength": 1 },
            "periodo": { "bsonType": "string", "pattern": "^[0-9]{4}-(0[1-9]|1[0-2])$" },
            "contenido": { "bsonType": "object" },
            "evaluaciones": {
              "bsonType": "array",
              "items": {
                "bsonType": "object",
                "required": ["id_evaluacion", "asesor_id", "rubrica_ref", "respuestas"],
                "additionalProperties": false,
                "properties": {
                  "id_evaluacion": { "bsonType": "string", "minLength": 1 },
                  "asesor_id": { "bsonType": "string", "pattern": "^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$" },
                  "rubrica_ref": {
                    "bsonType": "object",
                    "required": ["empresa_id", "carrera_id", "version_rubrica"],
                    "additionalProperties": false,
                    "properties": {
                      "empresa_id": { "bsonType": "string", "pattern": "^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$" },
                      "carrera_id": { "bsonType": "string", "pattern": "^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$" },
                      "version_rubrica": { "bsonType": "int", "minimum": 1 }
                    }
                  },
                  "respuestas": {
                    "bsonType": "array",
                    "minItems": 1,
                    "items": {
                      "bsonType": "object",
                      "required": ["codigo_criterio", "valor"],
                      "additionalProperties": false,
                      "properties": {
                        "codigo_criterio": { "bsonType": "string", "minLength": 1 },
                        "valor": { "bsonType": ["string", "int", "long", "double", "bool"] },
                        "comentario": { "bsonType": "string" }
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
}
```

### `catalogo_rubricas`

```json
{
  "$jsonSchema": {
    "bsonType": "object",
    "required": ["schema_version", "pg_id", "versiones"],
    "additionalProperties": false,
    "properties": {
      "_id": { "bsonType": "objectId" },
      "schema_version": { "bsonType": "int", "enum": [1] },
      "pg_id": { "bsonType": "string", "pattern": "^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$" },
      "versiones": {
        "bsonType": "array",
        "items": {
          "bsonType": "object",
          "required": ["carrera_id", "version_rubrica", "criterios"],
          "additionalProperties": false,
          "properties": {
            "carrera_id": { "bsonType": "string", "pattern": "^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$" },
            "version_rubrica": { "bsonType": "int", "minimum": 1 },
            "criterios": {
              "bsonType": "array",
              "minItems": 1,
              "items": {
                "bsonType": "object",
                "required": ["codigo_criterio", "nombre", "tipo_respuesta"],
                "additionalProperties": false,
                "properties": {
                  "codigo_criterio": { "bsonType": "string", "minLength": 1 },
                  "nombre": { "bsonType": "string", "minLength": 1 },
                  "tipo_respuesta": { "bsonType": "string", "enum": ["texto", "numero", "booleano"] },
                  "obligatorio": { "bsonType": "bool" }
                }
              }
            }
          }
        }
      }
    }
  }
}
```

## Ejemplos de estructura

Los UUID de los ejemplos representan referencias sintéticas. En el expediente, `pg_id` es `asignacion.id`; PostgreSQL resuelve desde ella estudiante, carrera, empresa y proyecto. El catálogo usa `empresa.id` como `pg_id`, conserva la carrera en cada variante y la evaluación apunta a la versión entera `1`.

### Ejemplo válido: catálogo versionado

```json
{
  "schema_version": 1,
  "pg_id": "10000000-0000-4000-8000-000000000004",
  "versiones": [
    {
      "carrera_id": "10000000-0000-4000-8000-000000000003",
      "version_rubrica": 1,
      "criterios": [
        {
          "codigo_criterio": "metodo_ambiental",
          "nombre": "Pertinencia del método ambiental",
          "tipo_respuesta": "texto",
          "obligatorio": true
        },
        {
          "codigo_criterio": "seguridad_campo",
          "nombre": "Seguridad de campo",
          "tipo_respuesta": "booleano",
          "obligatorio": true
        }
      ]
    }
  ]
}
```

### Ejemplo válido: expediente con reporte y evaluación

```json
{
  "schema_version": 1,
  "pg_id": "10000000-0000-4000-8000-000000000001",
  "reportes": [
    {
      "id_reporte": "reporte-interno-1",
      "periodo": "2026-05",
      "contenido": { "resumen": "Avance de seguimiento de manantiales." },
      "evaluaciones": [
        {
          "id_evaluacion": "evaluacion-interna-1",
          "asesor_id": "10000000-0000-4000-8000-000000000006",
          "rubrica_ref": {
            "empresa_id": "10000000-0000-4000-8000-000000000004",
            "carrera_id": "10000000-0000-4000-8000-000000000003",
            "version_rubrica": 1
          },
          "respuestas": [
            { "codigo_criterio": "metodo_ambiental", "valor": "Método pertinente para el sitio." },
            { "codigo_criterio": "seguridad_campo", "valor": true }
          ]
        }
      ]
    }
  ]
}
```

### Ejemplo inválido: respuesta sin valor

```json
{
  "schema_version": 1,
  "pg_id": "10000000-0000-4000-8000-000000000001",
  "reportes": [
    {
      "id_reporte": "reporte-interno-1",
      "periodo": "2026-05",
      "contenido": { "resumen": "Avance de seguimiento de manantiales." },
      "evaluaciones": [
        {
          "id_evaluacion": "evaluacion-interna-1",
          "asesor_id": "10000000-0000-4000-8000-000000000006",
          "rubrica_ref": {
            "empresa_id": "10000000-0000-4000-8000-000000000004",
            "carrera_id": "10000000-0000-4000-8000-000000000003",
            "version_rubrica": 1
          },
          "respuestas": [
            { "codigo_criterio": "metodo_ambiental" }
          ]
        }
      ]
    }
  ]
}
```

El segundo ejemplo se rechaza porque cada elemento de `respuestas` requiere tanto `codigo_criterio` como `valor`. Además, aunque la estructura sea válida, el JSON Schema derivado debe rechazar una evaluación que omita un criterio obligatorio de la versión referenciada (RD-09). La validez estructural no prueba que las referencias existan ni que coincidan con la asignación oficial.

## Recorrido de casos y reglas

- **D-01:** el reporte queda junto a su evaluación; `rubrica_ref` identifica la variante por empresa, carrera y versión. El catálogo conserva sus criterios para interpretar evaluaciones históricas (RD-09).
- **I-01:** el expediente enlaza con la asignación oficial de PostgreSQL y conserva solo su contenido documental. La respuesta integrada declara por separado la fuente y si un dato está ausente confirmado o no disponible (RD-01, RD-02, RD-12).
- **Referencias y ciclo de vida:** se valida el dueño oficial y el asesor permitido antes de aceptar contenido; la eliminación o falta de una referencia no autoriza inferir una identidad ni reescribir la historia (RD-06, RD-07).
- **Periodicidad:** `periodo` usa `YYYY-MM`; una validación de servicio mantiene como máximo un reporte por periodo para cada expediente (RD-08). Un arreglo `reportes: []` significa que la consulta documental confirmó que no hay reportes; un error al consultar la fuente se representa como no disponible, nunca como arreglo vacío.
