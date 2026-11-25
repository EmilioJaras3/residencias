# Revisión documental F3 — E3

**Fecha:** 2026-11-25. **Estado:** E2 revisada aprobada explícitamente; E3 reanudada y pendiente de aprobación. **Alcance:** cotejo documental solamente. No se ejecutaron API, UI, DDL, drivers ni bases.

## Guía y coherencia

- Se extrajo texto con `pypdf` de `Guia_Proyecto_Final_Bases_Datos (1).pdf`, páginas PDF 10–13. §7.3 (p. 10) pide diagrama, responsabilidades frontend/API/servicios/repositorios, tecnologías, matriz comparativa, fuentes de verdad y sincronización. §7.6 (p. 11) pide backend/API, separación de capas, drivers, validación, errores, autorización según alcance, configuración externa y contrato. §7.7 (pp. 11–12) exige UI funcional para usuarios definidos, participación relacional/documental/grafo e integración. §§7.8–8 (p. 12) requieren pruebas/documentación/configuración segura y describen integración por API → servicios → repositorios; no exposición de credenciales de bases al cliente.
- E1 conserva sus ocho encabezados H2 y cuatro casos R-01, D-01, G-01 e I-01. La UI completa autorizada queda bajo el mismo origen que API; `/docs` es referencia OpenAPI, no sustituto de la interfaz.
- E2 revisada fue aprobada con «si», en respuesta a «¿Aprobás esta E2 revisada para que retome E3 con cuentas y permisos incluidos?». Se cotejaron `docs/modelos/reglas_dominio.md` RD-06, RD-09, RD-13 y RD-14 y la matriz relacional: roles cerrados, sesiones revocables, hash/digest, control por solicitud y default-deny.

## Diseño E3 revisado

- UI: login individual, sesión actual, logout, cambio de contraseña y administración propia de sesiones. Token opaco solo en cookie same-origin `HttpOnly`, `Secure`, `SameSite=Lax`; mutaciones con CSRF y comprobación de origen. Cuenta inactiva o sesión expirada/revocada produce `401`; sesión autenticada sin permiso produce `403`.
- API humana: la autorización corre en servidor y valida cuenta/sesión, rol, operación y ownership/asignación actuales en cada solicitud. Estudiante accede a recursos propios; Asesor a estudiantes/asignaciones autorizados por RD-06; Coordinación administra catálogos, datos de asignación, cuentas y las relaciones autorizadas. Coordinación no obtiene acceso a expedientes/reportes/evaluaciones por su rol.
- Grafo: `TIENE_COMPETENCIA` es propio del Estudiante; Coordinación administra `REQUIERE_COMPETENCIA`, `CONOCE_EGRESADO` y `VINCULADO_A`; `OFRECE_PROYECTO` es derivada y de solo lectura. Asesor lee rúbrica solo en asignación autorizada; Coordinación puede leer catálogo y crear una nueva versión, nunca modificar/eliminar una versión publicada (RD-09).
- Máquina a máquina: el §51 del encargo conserva la clave API de entorno, server-side y exclusiva de `/admin/sync/diff`, `/admin/sync/run` y `/admin/sync/reconcile`. Solo inspecciona/reconstruye referencias y proyecciones derivadas dentro de E3. No habilita CRUD humano, lectura de expedientes/datos personales ni bypass RD-14; las rutas no se exponen en la UI. No hay clave, token ni ID de sesión en Web Storage, URL, logs o variables del frontend.
- Citas oficiales incorporadas: [FastAPI Security / APIKeyHeader](https://fastapi.tiangolo.com/reference/security/), [FastAPI Response Cookies](https://fastapi.tiangolo.com/advanced/response-cookies/), [OWASP Authorization](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html), [OWASP Session Management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html), [OWASP CSRF Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html).

## Verificaciones observadas

- `git diff --check`: **PASS** (salida 0). El diff whitespace se limitó a avisos de conversión CRLF/LF de Git; no hubo errores de whitespace.
- Revisión de whitespace en las siete superficies autorizadas: **PASS**, sin espacios finales.
- Conteo de encabezados H2 de `docs/propuesta.md`: **8**.
- Búsqueda de instrucciones vigentes para introducir/enviar/guardar la clave de servicio en el navegador: **0 coincidencias**. La clave aparece solo como secreto server-side para las tres rutas machine-to-machine especificadas.
- Matriz de rutas: **PASS** para Estudiante, Coordinación y Asesor; las tres rutas de sync constan como service-key-only. Inspección de contenido confirma `TIENE_COMPETENCIA` estudiante-propia, tres relaciones administradas por Coordinación y `OFRECE_PROYECTO` derivada read-only.
- Puerta de fase: **PASS**; `task.md` deja E3 pendiente de aprobación explícita y F4 cerrada. No se afirma implementación ni ejecución.
- No hubo instalaciones, builds, compilaciones, pruebas de aplicación, comandos Docker, inicialización de bases, DDL, commits ni cambios fuera de las superficies autorizadas.
- El árbol ya tenía cambios de E2/E1 fuera de las superficies autorizadas al inicio de esta tarea; se preservaron sin editarlos.

## Puerta

E3 queda actualizada y en revisión; detenerse hasta recibir aprobación explícita. F4 permanece cerrada.
