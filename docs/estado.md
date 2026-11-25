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

## F3 — E3 reanudada, pendiente de aprobación

- El [plan actualizado](../implementation_plan.md) y [puertas de fase](../task.md) registran la aprobación de E2 revisada y la reanudación documental de E3; E3 todavía requiere aprobación explícita.
- La [arquitectura](arquitectura.md) describe autenticación individual por sesión y autorización server-side conforme RD-13/RD-14; la clave API queda restringida a sincronización de proyecciones derivadas.
- Las [decisiones tecnológicas](decisiones-tecnologicas.md) mantienen Vue, FastAPI, PostgreSQL, MongoDB y Neo4j, con sesiones por cookie same-origin y clave de servicio separada. No se fijaron versiones ni se instalaron dependencias.
- El [cotejo de F3](pruebas/evidencias/f3_revision.md) registra §§7.3, 7.6–7.8 y 8 de la guía, coherencia E1/E2 y checks documentales.
- E3 queda en revisión y espera aprobación explícita. No iniciar F4 ni ejecutar API/DDL/pruebas. No se instaló, compiló, ejecutó ni probó la UI.

## Decisiones y pendientes

- PostgreSQL es fuente de identidad/estado; MongoDB y Neo4j conservan contenido/relaciones nativos. Outbox solo repara proyecciones derivadas, sin sobrescribir contenido nativo.
- Cambio aprobado para diseño: cuentas y permisos individuales Estudiante/Coordinación/Asesor; E2 revisada aprobada y E3 pendiente. La clave API compartida es una credencial server-side de mantenimiento derivado, jamás un bypass de autorización personal.
- La guía local §§7.3, 7.6–7.8 y 8 se cotejó en páginas digitales 10–13. `/docs` no sustituye la interfaz funcional.
