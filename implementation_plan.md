# Plan de implementación — F2: modelado de datos (E2)

**Estado:** plan de F2 aprobado por el usuario. F2 autorizada; F3 no autorizada.

## Objetivo

Traducir la [propuesta aprobada](docs/propuesta.md) a un modelo conceptual común y tres modelos lógicos. El criterio de la guía §7.2 es que representen el mismo dominio sin contradicciones, con una responsabilidad distinta para cada motor.

## Pasos y artefactos previstos

| Archivo en `docs/modelos/` | Trabajo previsto después de la aprobación |
|---|---|
| `conceptual.md` | Identificar las entidades del dominio y sus relaciones, con multiplicidades y supuestos de ambas modalidades. Representarlas en un diagrama Mermaid independiente del motor. |
| `relacional.md` | Proponer 6–8 tablas de dominio como rango de referencia. Definir entidades, atributos, tipos, claves primarias y foráneas, cardinalidades y restricciones. Justificar cada índice con la consulta que atendería. Describir cupo, una sola asignación activa por estudiante y el comportamiento esperado ante concurrencia o rollback, sin implementar transacciones. |
| `documental.md` | Proponer 2–3 colecciones como rango de referencia. Justificar qué se anida (p. ej., reportes mensuales y evaluaciones) y qué se referencia por identidad oficial. Documentar `schema_version`, el `$jsonSchema` de diseño y dos ejemplos: un documento válido y uno inválido con causa de rechazo. No aplicar el validador a MongoDB. |
| `grafo.md` | Proponer 4–6 etiquetas y 5–8 tipos de relación como rangos de referencia. Describir propiedades, identidad y unicidad, dirección y cardinalidades esperadas. Mantener separadas la recomendación de proyectos por competencias y la búsqueda de la ruta de contacto más corta. |
| `diccionario_datos.md` | Unificar nombres, tipos lógicos, identificadores, referencias y significado de cada dato. Incluir una tabla de coherencia cruzada con cada entidad, bases en las que aparece, campos replicados, justificación, fuente de verdad y regla asociada. Indicar «ninguno» cuando no haya réplica. |
| `reglas_dominio.md` | Identificar las reglas como `RD-01`, `RD-02`, etc. Vincular cada una con su dueño, restricciones y casos de E1. No confundir un dato ausente confirmado con una fuente no disponible. |

## Criterios de aceptación

- Los tres modelos usan referencias coherentes en tipo, significado y cardinalidad. PostgreSQL conserva la identidad y el estado oficiales; MongoDB posee el contenido flexible y Neo4j las relaciones propias. No hay duplicación sin dueño ni justificación.
- Los casos R-01, D-01, G-01 e I-01 de E1 se pueden recorrer con los modelos propuestos. En particular, ni el perfil integrado ni el grafo se convierten en copias completas de los otros motores.
- Se detectan y corrigen las contradicciones de nombres, tipos, reglas, direcciones y cardinalidades antes de solicitar revisión. Los nuevos supuestos quedan registrados.

## Verificación y cierre, después de ejecutar F2

- Cotejar los seis documentos con §7.2 y los casos de E1; comprobar el diagrama, la coherencia cruzada y la diferencia entre los dos ejemplos documentales. Registrar la revisión y los resultados reales de `git diff --check` en `docs/pruebas/evidencias/f2_revision.md`.
- Actualizar `task.md`, `docs/estado.md`, `docs/supuestos.md` si corresponde y `walkthrough.md`. Detenerse para pedir aprobación de E2 antes de planificar F3.

**Fuera de F2:** arquitectura y contratos de sincronización, código, DDL, consultas o validadores aplicados a los motores, semillas, pruebas de ejecución y cambios en Docker. La equivalencia de `/docs` con la interfaz de §7.7 sigue pendiente.
