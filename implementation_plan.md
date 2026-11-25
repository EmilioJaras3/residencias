# Plan de implementación — F3: arquitectura y selección tecnológica (E3)

**Estado:** E2 revisada fue aprobada explícitamente el 2026-11-25; E3 se reanuda para cotejo documental y queda pendiente de aprobación explícita. F4 permanece bloqueada hasta aprobar E3.

## Registro de alcance

- **2026-11-24 — instrucción literal del usuario:** «autorizo ponerlo dentro y desarolalo bien comepleto no lo minimo lo masximo». Se incorpora la interfaz funcional completa al alcance del proyecto. La propuesta E1 se actualiza para no tratar `/docs` como interfaz de usuario ni como excepción de rúbrica. No se edita el encargo maestro ni las reglas persistentes.
- **2026-11-25 — cotejo con el encargo maestro, §51:** se conserva el requisito de clave API mínima compartida por entorno. El diseño E3 previo fue supersedido: tras aprobar E2 revisada, la clave queda como secreto server-side solo para sincronización derivada; la UI usa cuenta individual/sesión y la clave nunca habilita autorización personal. Se mantienen referencias oficiales de FastAPI/Vite/OWASP. No se modifica el encargo maestro.

## Registro de alcance — revisión E2

- **2026-11-25 — instrucción literal del usuario:** «si autorizaas tambien cuentas y permisos para esos perfilesz». Se reabre E2 para cuentas/roles/sesiones y autorización de exactamente Estudiante, Coordinación y Asesor. PostgreSQL será dueño exclusivo de registros auth técnicos, excluidos de `identidad` y sin duplicación en MongoDB/Neo4j. No se crea auto-registro, credenciales por defecto ni datos personales reales.
- **2026-11-25 — aprobación literal de E2 revisada:** «si», en respuesta a «¿Aprobás esta E2 revisada para que retome E3 con cuentas y permisos incluidos?». E2 queda aprobada; retomar E3 documentalmente, pendiente de aprobación E3.

## Objetivo y límites

Preparar `docs/arquitectura.md` y `docs/decisiones-tecnologicas.md`, actualizar `docs/propuesta.md`, registrar evidencia documental, actualizar `docs/estado.md` y `walkthrough.md`. La arquitectura cubre Vue UI → API REST → controladores → servicios → repositorio por motor → PostgreSQL/MongoDB/Neo4j. Las decisiones mantienen Python/FastAPI y las tres bases como punto de partida, justifican UI y drivers con fuentes oficiales actuales y establecen la propiedad de datos y la sincronización proyectada.

El trabajo vigente es cotejo y actualización documental de E3, sin escribir ni instalar código/dependencias, compilar, probar motores ni modificar Docker/entorno. La clave API compartida es secreto server-side solo para sincronización de proyecciones derivadas; no concede autorización personal. E3 debe aprobarse explícitamente antes de iniciar F4.

## Trabajo y aceptación

1. Cotejar con la guía local §§7.3, 7.6–7.8 y 8, la E1 actualizada, E2 aprobada y el encargo maestro. La guía exige una interfaz funcional; `/docs` es solo referencia OpenAPI.
2. En `docs/propuesta.md`, incorporar la UI web funcional completa y su relación con los casos R-01, D-01, G-01 e I-01. Mantener las ocho secciones E1, las exclusiones ajenas a UI y el límite de que F3 no implementa interfaces.
3. En `docs/arquitectura.md`, documentar capas/UI, navegación, responsividad, formularios, CRUD por API, login/sesión/logout/contraseña, autorización por rol/operación/objeto, clave de servicio restringida, errores `401`/`403`, rutas preliminares, propiedad de datos, outbox, retries acotados, `diff` y `reconcile`.
4. En `docs/decisiones-tecnologicas.md`, ponderar alternativas para UI, API, drivers y pruebas con criterios de documentación/mantenimiento oficial, aprendizaje, Docker/local, plazo al 2026-11-27 y soporte. Justificar cada selección y enlazar documentación primaria verificada. No fijar versiones ni instalar paquetes.
5. Verificar documentalmente que E1/E2 y los cuatro casos sean coherentes; guardar el cotejo real en `docs/pruebas/evidencias/f3_revision.md`. Actualizar el estado local y un walkthrough breve, sin afirmar que se ejecutó software.
6. Dejar la puerta explícita: solicitar aprobación de E3 y detenerse. F4 solo comienza después de esa aprobación.

## Restricciones de consistencia

- PostgreSQL posee identidad y estado oficiales. MongoDB posee expedientes, reportes, evaluaciones y rúbricas; Neo4j posee relaciones de competencias/contacto. Proyectar solo referencias/campos derivados autorizados, nunca replicar contenido nativo.
- La escritura autoritativa y `outbox_events` ocurren en una misma transacción PostgreSQL. Tras commit, aplicar proyecciones idempotentes con límite de intentos y observabilidad; reportar por base `committed`/`partial`/`failed` y evento `pending`/`failed`.
- `diff`/`reconcile` reparan referencias/relaciones derivadas desde PostgreSQL; no reescriben contenido documental ni relaciones Neo4j propias. Mantener separado dato ausente confirmado de fuente no disponible/desconocida.
- No usar transacciones distribuidas ni microservicios. La UI nunca accede directamente a bases.
