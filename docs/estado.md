# Estado y reanudación

## F0 — Verificada

- Se creó el repositorio independiente en la rama `f0-environment` con las carpetas requeridas. El proyecto Compose se probó con las imágenes fijadas; no se descargaron imágenes ni se compiló.
- Los tres servicios quedaron `running healthy`: PostgreSQL **16.13**, MongoDB **8.0.38** y Neo4j **2026.10.2 Community**. Las consultas autenticadas y salidas están en [evidencia F0](pruebas/evidencias/f0_versiones.md).
- Puertos de base `55433`, `57018`, `57688` y puerto previsto de API `8001` estaban libres antes del arranque. F0 no levantó API.

## F1 — E1 aprobada, UI incorporada por autorización posterior

- La [propuesta](propuesta.md) conserva el alcance de residencias/servicio social y los cuatro casos E1.
- El 2026-11-24 el usuario autorizó incorporar una interfaz funcional completa: «autorizo ponerlo dentro y desarolalo bien comepleto no lo minimo lo masximo». Ahora la UI está en alcance; `/docs` es referencia OpenAPI y no UI sustitutiva. E2 revisada incorporó cuentas/permisos y recibió aprobación explícita del usuario el 2026-11-25 («si»); E3 se reanuda y se actualiza para reflejarla.
- La [revisión E1](pruebas/evidencias/f1_revision.md) permanece como evidencia documental de la versión anterior; la ampliación queda documentada en el plan de F3.

## F2 — E2 revisada aprobada

- El modelo común y los modelos [relacional](modelos/relacional.md), [documental](modelos/documental.md) y [de grafo](modelos/grafo.md) están acompañados por el [diccionario](modelos/diccionario_datos.md) y las [reglas](modelos/reglas_dominio.md).
- El 2026-11-25 el usuario autorizó «si autorizaas tambien cuentas y permisos para esos perfilesz» y luego aprobó E2 revisada con «si». El modelo incluye cuentas y permisos de exactamente Estudiante, Coordinación y Asesor. La [revisión suplementaria F2](pruebas/evidencias/f2_revision.md) conserva evidencia anterior y documenta el cambio.

## F3 — Cerrada por continuidad

- La [arquitectura](arquitectura.md) describe autenticación individual por sesión y autorización server-side conforme RD-13/RD-14; la clave API queda restringida a sincronización de proyecciones derivadas.
- Las [decisiones tecnológicas](decisiones-tecnologicas.md) mantienen Vue, FastAPI, PostgreSQL, MongoDB y Neo4j, con sesiones por cookie same-origin y clave de servicio separada.
- El [cotejo de F3](pruebas/evidencias/f3_revision.md) registra §§7.3, 7.6–7.8 y 8 de la guía, coherencia E1/E2 y checks documentales.
- E3 se cierra por continuidad con la autorización global del usuario del 2026-11-25: «te doy autorización de todo lo que preguntes, y decide a base de resultados las mejores decisiones hasta que termines todo».

## F4 — Implementada y verificada

- Esquema PostgreSQL con 11 tablas, 17 FK, 20 checks nombrados, índice parcial de asignación activa y `fn_crear_asignacion` transaccional ([evidencia](pruebas/evidencias/f4_postgresql.md)).
- Validadores `$jsonSchema` estrictos y semilla documental para expedientes y catálogo de rúbricas ([evidencia](pruebas/evidencias/f4_documental.md)).
- Grafo con restricción de identidad, 12 entidades, 17 relaciones, recomendación G-01 y ruta de contacto verificadas ([evidencia](pruebas/evidencias/f4_grafo.md)).
- Bootstrap idempotente con `--reset` opcional y verificación cruzada `check_consistency.py`; dos ejecuciones consecutivas conservan los mismos conteos ([evidencia](pruebas/evidencias/f4_bootstrap.md)).
- Suite de 38 pruebas contra motores reales: 13 relacionales, 9 documentales, 8 de grafo y 8 de coherencia, todas aprobadas ([evidencia](pruebas/evidencias/f4_pruebas.md)).

## Decisiones y pendientes

- PostgreSQL es fuente de identidad/estado; MongoDB y Neo4j conservan contenido/relaciones nativos. Outbox solo repara proyecciones derivadas, sin sobrescribir contenido nativo.
- Cuentas y permisos individuales Estudiante/Coordinación/Asesor aprobados. La clave API compartida es una credencial server-side de mantenimiento derivado, jamás un bypass de autorización personal.
- La guía local §§7.3, 7.6–7.8 y 8 se cotejó en páginas digitales 10–13. `/docs` no sustituye la interfaz funcional.
- Siguiente: F5 (capa de catálogo y servicios), F6 (API, autenticación y UI) y F7 (integración, rendimiento, documentación y auditoría final).


## F5 — Catálogo de operaciones

- Catálogo OP-REL/DOC/GRA/INT con 19 operaciones (normal, límite y error), ejecutables con scripts/run_catalog.py; la evidencia histórica se conserva y se contrasta con una ejecución nueva.

## F6 — Backend, API y UI

- Backend FastAPI por capas con repositorios por motor, autenticación Argon2id, sesiones, CSRF, RBAC, CRUD por base, endpoints integrados, outbox, health, diff/run/reconcile.
- OpenAPI exportado en docs/api/openapi.json.
- UI Vue 3 + TypeScript + Vite en `frontend/`, con vistas ajustadas a los permisos de cada rol.
- Suites separadas en `tests/unit`, `tests/integration` y `tests/e2e`.
- Cuentas de demostración provisionadas con scripts/seed_accounts.py.

## F7 — Integración, rendimiento y auditoría

- La simulación distingue indisponibilidad de Neo4j, ausencia confirmada de una arista y recuperación. El JSON histórico se conserva.
- Los resultados de rendimiento históricos se distinguen de las mediciones nuevas con procedencia registrada.
- El catálogo API verifica estado HTTP y contenido esperado con las cuentas autorizadas.
- Informe final con matriz de siete tipos de prueba (docs/pruebas/evidencias/f7_informe_final.md).
- README actualizado con instrucciones completas de puesta en marcha.
