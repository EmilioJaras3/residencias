# E3 — Arquitectura, UI y tecnologías

El Entregable 3 propone una sola aplicación con UI web completa conectada por API a tres repositorios especializados. La interfaz entra en alcance por autorización del 2026-11-24; `/docs` queda como referencia de API.

1. **Arquitectura:** revisá el flujo cliente/UI → REST API → controladores → servicios → repositorio por motor. Cada sección de datos conserva fuente y estado.
2. **Consistencia:** el diseño registra entidad y evento outbox en la misma transacción PostgreSQL; luego proyecta referencias derivadas con reintentos limitados. Un fallo secundario se presenta como parcial, no como éxito completo.
3. **Tecnologías:** compará la UI, FastAPI y drivers con la matriz ponderada y documentación oficial. Las versiones se decidirán antes de instalar; no se instaló nada en F3.
4. **Acceso UI:** E2 revisada fue aprobada explícitamente («si») el 2026-11-25. Estudiante, Coordinación y Asesor inician sesión individual; el servidor valida rol, operación y ownership/asignación en cada solicitud. La UI usa cookie same-origin `HttpOnly`, `Secure`, `SameSite` explícito y protecciones CSRF/origen. La clave API es independiente, server-side y exclusiva de sincronización máquina a máquina de proyecciones derivadas; no habilita UI ni CRUD personal. `/docs` queda como referencia API.

**Puerta:** E3 está reanudada, actualizada con E2 aprobada y espera aprobación explícita. No se inició F4; no hay ejecución de API, DDL, bases ni UI. Revisá la [evidencia documental](docs/pruebas/evidencias/f3_revision.md), la [arquitectura](docs/arquitectura.md) y las [decisiones](docs/decisiones-tecnologicas.md).


## Puerta reabierta — E2, 2026-11-25

El usuario autorizó «si autorizaas tambien cuentas y permisos para esos perfilesz» y luego aprobó la E2 revisada con «si». PostgreSQL es único dueño de cuentas/roles/sesiones técnicas, excluidas de `identidad`; las sesiones revocables y la autorización server-side siguen RD-13/RD-14. Esto es diseño documental, no implementación verificada.

E3 se reanudó y sus documentos ahora reflejan login/cookie segura/CSRF, permisos exactos por rol y clave de servicio limitada a sync derivado. E3 aún requiere aprobación explícita; F4 permanece cerrada. No se cambió código, bases, Docker ni dependencias.
