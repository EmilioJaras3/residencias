# RedResidencias UPCH — Puertas de fase

**Estado:** F0–F4 cerradas. El 2026-11-25 el usuario autorizó el avance continuo: «te doy autorización de todo lo que preguntes, y decide a base de resultados las mejores decisiones hasta que termines todo». F5–F7 se ejecutan en orden con evidencia real.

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
- [x] **2026-11-24 — cambio de alcance autorizado:** el usuario respondió «autorizo ponerlo dentro y desarolalo bien comepleto no lo minimo lo masximo». La interfaz web funcional completa se incorpora al proyecto; `/docs` queda como referencia API, no como interfaz sustituta.

## F2 — E2: modelado de datos

- [x] Preparar plan de F2 y aprobación (plan conservado en commit `a129bad`).
- [x] Documentar modelos, diccionario y reglas.
- [x] Cotejar coherencia con casos E1 y guardar [revisión](docs/pruebas/evidencias/f2_revision.md).
- [x] Recibir aprobación explícita de E2 antes de preparar F3.
- [x] Reabrir y revisar la enmienda E2 de cuentas/permisos; corregir los hallazgos del revisor independiente.
- [x] Obtener aprobación explícita de la E2 revisada antes de reanudar E3.

## F3 — E3: arquitectura, UI y selección tecnológica

- [x] Plan aprobado; F3 autorizada.
- [x] Actualizar E1 al alcance de interfaz funcional autorizado.
- [x] Preparar arquitectura por capas, ownership, outbox y contrato de estados por fuente.
- [x] Preparar matriz ponderada y decisiones por componente con fuentes oficiales.
- [x] Cotejar E1/E2 y §§7.3, 7.7–7.8; guardar evidencia documental y actualizar estado/walkthrough.
- [x] Actualizar y cotejar E3 con la E2 aprobada; dejarla en revisión.
- [x] **2026-11-25 — aprobación por continuidad:** instrucción literal «sigue con la propuesta que había quedado» y luego «te doy autorización de todo lo que preguntes... hasta que termines todo». E3 se cierra y F4 arranca sin nuevas puertas.

## F4 — E4: implementación de las tres bases

- [x] Plan de F4 escrito y autorización global registrada.
- [x] DDL relacional con identidad tipada, restricciones, índices y `outbox_events`.
- [x] Función transaccional de asignación con cupo, unicidad activa y errores de dominio.
- [x] Semilla relacional determinista.
- [x] Validadores `$jsonSchema`, índices y semilla documental.
- [x] Restricciones, semilla con `MERGE` y consultas de grafo.
- [x] `scripts/bootstrap.py` idempotente y `scripts/check_consistency.py`.
- [x] Pruebas por base y cruzadas, ejecutadas con evidencia (38 aprobadas).
- [x] `docs/pruebas/evidencias/f4_*.md`, estado y walkthrough.

## F5 — E5: catálogo de operaciones y consultas

- [x] Catálogo OP-REL/DOC/GRA/INT con casos normal, límite y error (19 operaciones).
- [x] `scripts/run_catalog.py` genera evidencia por operación y verifica el código de error esperado. La captura histórica no sustituye una ejecución actual.

## F6 — E6: backend, API y UI funcional

- [x] Backend por capas con repositorios por motor y una instancia de cliente por motor.
- [x] Autenticación individual, sesiones, CSRF y autorización RD-14.
- [x] CRUD por base, endpoints integrados, outbox, health, diff/run/reconcile.
- [x] OpenAPI exportado y contrato documentado (`docs/api/openapi.json`).
- [x] UI Vue 3 + TypeScript + Vite con vistas por rol (`frontend/`).
- [x] Suites unitarias y de integración en `tests/unit` y `tests/integration`.

## F7 — E7/E8: integración, pruebas y documentación

- [x] Suite E2E optativa para API y UI; el resultado de una ejecución no se deduce de su presencia.
- [x] Escenario reproducible de caída de Neo4j con diff/reconcile sin borrar datos nativos de MongoDB.
- [x] Pruebas negativas y de rendimiento básico.
- [x] `run_catalog` contra la API con evidencia.
- [x] Reporte con la matriz de los siete tipos de prueba.
- [x] README con comandos de arranque y verificación alineados al árbol actual.

## Registro de alcance

- **2026-11-24 — autorización literal:** «autorizo ponerlo dentro y desarolalo bien comepleto no lo minimo lo masximo». La UI funcional completa entra en alcance.
- **2026-11-25 — autorización literal que reabre E2:** «si autorizaas tambien cuentas y permisos para esos perfilesz». Cuentas y permisos para Estudiante, Coordinación y Asesor; PostgreSQL conserva las tablas técnicas.
- **2026-11-25 — aprobación literal de E2 revisada:** «si». E2 aprobada y E3 reanudada.
- **2026-11-25 — continuación y autorización global:** «sigue con la propuesta que había quedado» y «te doy autorización de todo lo que preguntes, y decide a base de resultados las mejores decisiones hasta que termines todo». Se eliminan las puertas de aprobación por fase; se mantiene la disciplina de evidencia, una fase por vez y corrección de fallos sin debilitar pruebas.
