# RedResidencias UPCH — Puertas de fase

**Estado:** F0 verificada; E1 aprobada; E2 revisada y aprobada explícitamente el 2026-11-25; E3 reanudada y en revisión documental, pendiente de aprobación explícita. No iniciar F4.

## F0 — Entorno y esqueleto

- [x] Confirmar herramientas, imágenes en caché y puertos.
- [x] Crear esqueleto con Git, documentación inicial y Compose aislado.
- [x] Levantar y verificar los tres motores con clientes autenticados.
- [x] Registrar comandos, resultados y versiones; cerrar estado y walkthrough.
- [x] Confirmar alcance preliminar y autorización para preparar F1.

## F1 — E1: propuesta de aplicación

- [x] Preparar plan de F1 y aprobación (commit `7290346`).
- [x] Redactar propuesta, cuatro casos y matriz preliminar.
- [x] Cotejar E1, evidencia, estado y walkthrough.
- [x] Obtener aprobación explícita de E1 antes de F2.
- [x] **2026-11-24 — cambio de alcance autorizado:** el usuario respondió «autorizo ponerlo dentro y desarolalo bien comepleto no lo minimo lo masximo». La interfaz web funcional completa se incorpora al proyecto; `/docs` queda como referencia API, no como interfaz sustituta. Se conserva la instrucción maestra y se documenta la excepción autorizada en la propuesta/arquitectura.

## F2 — E2: modelado de datos

- [x] Preparar plan de F2 y aprobación (plan conservado en commit `a129bad`).
- [x] Documentar modelos, diccionario y reglas.
- [x] Cotejar coherencia con casos E1 y guardar [revisión](docs/pruebas/evidencias/f2_revision.md).
- [x] Recibir aprobación explícita de E2 antes de preparar F3.
- [x] Reabrir y revisar la enmienda E2 de cuentas/permisos; corregir los hallazgos del revisor independiente.
- [x] Obtener aprobación explícita de la E2 revisada antes de reanudar E3.

## F3 — E3: arquitectura, UI y selección tecnológica (EN REVISIÓN)

- [x] Plan aprobado; F3 autorizada.
- [x] Actualizar E1 al alcance de interfaz funcional autorizado.
- [x] Preparar arquitectura por capas, ownership, outbox y contrato de estados por fuente.
- [x] Preparar matriz ponderada y decisiones por componente con fuentes oficiales.
- [x] Cotejar E1/E2 y §§7.3, 7.7–7.8; guardar evidencia documental y actualizar estado/walkthrough.
- [x] Actualizar y cotejar E3 con la E2 aprobada; dejarla en revisión.
- [ ] Obtener aprobación explícita de E3 antes de iniciar F4; F4 permanece cerrada.

## Registro de alcance

La frase literal del usuario del 2026-11-24 queda registrada arriba.

- **2026-11-25 — autorización literal que reabre E2:** «si autorizaas tambien cuentas y permisos para esos perfilesz». E1/E2 revisadas proponen cuentas y permisos para exactamente Estudiante, Coordinación y Asesor, sin auto-registro público. PostgreSQL conserva cuentas/roles/sesiones técnicas; no se añaden a `identidad` ni se proyectan a MongoDB/Neo4j. E2 espera revisión/aprobación explícita.
- **2026-11-25 — aprobación literal de E2 revisada:** «si», en respuesta a «¿Aprobás esta E2 revisada para que retome E3 con cuentas y permisos incluidos?». E2 queda aprobada y se reanuda el cotejo documental de E3. E3 aún espera aprobación explícita; F4 permanece cerrada.
- Antes de esa aprobación, E3 estaba pausada y su versión documental era stale: las notas UI de autenticación por clave únicamente debían revisarse después de aprobar E2 revisada. Ahora se actualizan únicamente los documentos autorizados de E3; no se implementa código.
- Revisión independiente E2: se aclararon acciones/objetos por rol; se alineó `identificador_login` con su restricción única y se declaró la PK de sesión; RD-13/RD-14 se integraron de forma continua en la tabla Markdown. Dos rechecks focalizados confirmaron los hallazgos corregidos antes de la aprobación explícita del usuario registrada arriba.
- Engram no pudo resolver el proyecto sin ambigüedad; la copia/mirror de memoria queda pendiente y el seguimiento local está en este archivo y en `docs/pruebas/evidencias/f2_revision.md`.
