# Modelo lógico de grafo — Neo4j

Neo4j posee las relaciones de competencias y contacto. No replica catálogos completos, asignaciones, expedientes ni estado oficial de PostgreSQL. Cada nodo usa exactamente el UUID canónico de PostgreSQL, serializado como texto UUID minúsculo; el grafo no genera identidad alternativa.

## Etiquetas e identidad

Se proponen seis etiquetas: `entidad` común y `estudiante`, `egresado`, `proyecto_residencia`, `empresa`, `competencia`.

| Etiqueta | Significado |
|---|---|
| `entidad` | `id` único y canónico, igual al UUID PostgreSQL en texto minúsculo. |
| `estudiante` | Marcador para el UUID de estudiante PostgreSQL. |
| `egresado` | Marcador adicional sobre el mismo nodo de estudiante cuando PG indica `EGRESADO`; no es identidad ni persona aparte. |
| `proyecto_residencia` | Referencia por UUID al proyecto PG. Cupo y estado no se copian; se validan en PG. |
| `empresa` | Referencia por UUID a empresa PG, sin catálogo duplicado. |
| `competencia` | Referencia por UUID al catálogo PG; las asociaciones pertenecen al grafo. |

La propiedad necesaria en `entidad` es `id`; nombres y catálogos completos se resuelven desde su autoridad. Un estado desactualizado en el grafo nunca reemplaza a PG. Se exige unicidad de `entidad.id` y, por tipo de relación, un único par ordenado de extremos. Esta última es una invariante lógica de escrituras idempotentes; no se afirma como restricción nativa de Neo4j.

## Relaciones dirigidas

| Tipo | Dirección | Multiplicidades esperadas | Propiedad y restricción |
|---|---|---|---|
| `TIENE_COMPETENCIA` | `estudiante → competencia` | estudiante `0..*`; competencia `0..*` | Hecho propio del grafo; par ordenado único. |
| `REQUIERE_COMPETENCIA` | `proyecto_residencia → competencia` | proyecto `0..*`; competencia `0..*` | Hecho propio; el proyecto sin competencias no es candidato a recomendación; par ordenado único. |
| `CONOCE_EGRESADO` | `estudiante → egresado` | origen `0..*`; destino `0..*` | Hecho propio, dirigido, sin autoenlace; destino lleva también etiqueta `estudiante`; par único. |
| `VINCULADO_A` | `egresado → empresa` | egresado `0..*`; empresa `0..*` | Hecho propio, dirigido, sin autoenlace; par único; no equivale a contratación. |
| `OFRECE_PROYECTO` | `empresa → proyecto_residencia` | empresa `0..*`; proyecto `1` empresa | Proyección de solo lectura desde `proyecto_residencia.empresa_id` en PG; no es verdad independiente ni ruta de contacto. |

Los cuatro primeros tipos son relaciones cuya autoridad es Neo4j. `OFRECE_PROYECTO` solo facilita filtrar por empresa; PG sigue siendo autoridad y una discrepancia se resuelve allí. El receptor `empresa` se usa en ambas modalidades como **supuesto E2**.

## Recomendación y afinidad por competencias

La puntuación de un proyecto es el número de competencias en la intersección de `TIENE_COMPETENCIA` del estudiante y `REQUIERE_COMPETENCIA` del proyecto. Se ordena de mayor a menor coincidencia; un empate se puede resolver por UUID de proyecto para mantener resultado estable. La afinidad entre pares se calcula con la intersección de competencias de ambos estudiantes. Ni puntuaciones ni aristas de afinidad se guardan redundantemente.

Neo4j devuelve candidatos por ID; antes de mostrarlos se confirma en PG que el estudiante está `ACTIVO` y el proyecto `ABIERTO`. Sin coincidencias se informa que no hay proyecto afín, siempre que la identidad consultada esté representada en el grafo. Si la identidad existe en PG pero falta su nodo esperado, el resultado es desconocido por proyección faltante, no una búsqueda sin coincidencias. Una fuente no disponible tampoco se presenta como lista vacía. En G-01, Monitoreo de cuencas comparte SIG y muestreo ambiental con Mateo, frente a una competencia compartida por Cartografía de cobertura vegetal.

## Ruta de contacto más corta

La búsqueda recorre solo `CONOCE_EGRESADO` y `VINCULADO_A`, en dirección estudiante→egresado→empresa. No usa `OFRECE_PROYECTO`, `TIENE_COMPETENCIA` ni `REQUIERE_COMPETENCIA`. G-01 muestra una ruta de dos relaciones Mateo→Ana Torres→Empresa Andina y ninguna relación directa Mateo→empresa. La recomendación de proyectos y la ruta de contacto son consultas independientes: un resultado ausente no cancela el otro.

Se busca el mínimo número de relaciones en el grafo dirigido no ponderado y no se repiten nodos. Para afirmar el mínimo global no se impone límite arbitrario de saltos. Si no hay ruta, el algoritmo puede visitar todo el subgrafo de contacto alcanzable: peor caso `O(V+E)` tiempo y `O(V)` memoria sobre los vértices/aristas visitados. Solo se confirma ausencia de camino si los dos extremos esperados están proyectados y la búsqueda concluye correctamente sobre el contexto aplicable. Una proyección faltante o una búsqueda fallida o inconclusa deja el resultado desconocido (RD-12).
