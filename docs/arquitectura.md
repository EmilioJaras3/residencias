# Arquitectura de RedResidencias UPCH

E3 define una sola aplicación web. La interfaz funcional completa atiende a estudiantes, coordinación y asesores; la UI usa exclusivamente la API REST y `/docs` es documentación OpenAPI, no sustituto de la interfaz.

## Componentes y flujo

```mermaid
flowchart LR
  persona[Estudiante / Coordinación / Asesor] --> ui[UI web Vue 3]
  ui -->|JSON| api[API REST FastAPI]
  api --> ctrl[Controladores]
  ctrl --> svc[Servicios]
  svc --> rpg[Repositorio relacional] --> pg[(PostgreSQL)]
  svc --> rm[Repositorio documental] --> mongo[(MongoDB)]
  svc --> rg[Repositorio de grafo] --> neo[(Neo4j)]
  svc --> ob[Outbox y despachador en la misma aplicación]
  ob --> pg
  ob -. proyección derivada post-commit .-> rm
  ob -. proyección derivada post-commit .-> rg
```

La UI se publica como archivos estáticos de la aplicación web bajo el mismo origen que la API; los paths de interfaz se separan de `/api`. El navegador nunca recibe drivers, credenciales ni acceso directo a los motores.

| Capa | Responsabilidad | Límite |
|---|---|---|
| UI web | Navegación, formularios, estados de carga/vacío/error/parcial y vistas por rol. | Usa sesión individual mediante cookie del mismo origen; no recibe la clave de servicio, drivers ni credenciales de bases. La visibilidad de controles mejora UX, pero no autoriza operaciones. |
| API REST | Contrato, autenticación de sesión, validación HTTP, autorización por operación/objeto, respuestas y OpenAPI. | En cada solicitud humana valida cuenta/sesión activas, rol, operación y ownership/asignación. Solo las rutas de mantenimiento máquina a máquina validan la clave de servicio del entorno. |
| Controladores | Traducen rutas/verbos a llamadas de servicio y mapean resultados. | No abren conexiones ni deciden reglas de negocio. |
| Servicios | Aplican RD-01–RD-14, coordinan fuentes y componen perfil integrado. | Deniegan por defecto y comprueban las reglas en cada petición; no declaran éxito completo si hay proyección pendiente/fallida. |
| Repositorio PostgreSQL | Identidad, estado, asignaciones y outbox transaccional. | No trata índice como sustituto de regla transaccional. |
| Repositorio MongoDB | Expedientes, reportes/evaluaciones, versiones de rúbrica. | Una proyección nunca reemplaza contenido documental nativo. |
| Repositorio Neo4j | Cuatro aristas nativas, recomendaciones y rutas. | No usa `OFRECE_PROYECTO` como contacto ni sobrescribe relaciones propias. |

### Límite de las rutas de grafo implementadas

`GET /api/graph/recommendations/{student_id}` y `GET /api/graph/contact-route` son las rutas de lectura de grafo implementadas actualmente. El controlador comprueba que la sesión sea de estudiante y que el identificador solicitado sea el propio; el servicio coordina las lecturas PostgreSQL/Neo4j y compone la respuesta, y los repositorios encapsulan cada motor. Una proyección de grafo ausente se informa como no disponible, no como resultado vacío; una ruta de contacto vacía confirmada conserva `existe: false`. No se documentan aquí como disponibles rutas preliminares de CRUD de relaciones que no forman parte de las rutas montadas en la aplicación.

## Interfaz funcional autorizada

La UI ofrece login individual, vista de sesión actual y logout, además de vistas por rol para Estudiante, Coordinación y Asesor. El servidor autentica una cuenta aprovisionada y crea una sesión opaca, revocable y con expiración: PostgreSQL conserva únicamente el digest del token y sus marcas de tiempo/estado; la contraseña se conserva solo como hash adaptativo seguro conforme a RD-13. El navegador recibe el token únicamente en cookie del mismo origen con `HttpOnly`, `Secure` y `SameSite=Lax`; no va en Web Storage, URL, logs ni variables de build. Las llamadas UI→API autentican solo mediante esa cookie de usuario; nunca incluyen la clave API de servicio. Las mutaciones validan token anti-CSRF y `Origin`/`Referer`; el diseño requiere HTTPS para el atributo `Secure`. Cuenta inactiva bloquea solicitudes; estado de cuenta reporta `active`/`inactive` y de sesión `active`/`expired`/`revoked`, sin exponer IDs de sesión. FastAPI documenta cookies de respuesta; OWASP describe autorización, gestión de sesión y defensas CSRF. [FastAPI: Response Cookies](https://fastapi.tiangolo.com/advanced/response-cookies/), [OWASP: Authorization](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html), [OWASP: Session Management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html), [OWASP: CSRF Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html).

El §51 del encargo maestro conserva además una clave API de entorno, exclusivamente para llamadas máquina a máquina confiables a `/admin/sync/diff`, `/admin/sync/run` y `/admin/sync/reconcile`. Solo permite inspeccionar o reconstruir proyecciones/referencias derivadas dentro de los límites de E3: nunca concede CRUD humano, acceso a expedientes personales ni bypass de RD-14. Estas rutas no se invocan desde la UI. No se incluye el secreto en el bundle, headers del navegador, URL o logs. FastAPI documenta `APIKeyHeader` como mecanismo de extracción para esas rutas. [FastAPI: APIKeyHeader](https://fastapi.tiangolo.com/reference/security/).

| Vista | Flujo | Comportamiento esperado |
|---|---|---|
| Perfil/resumen | Estudiante, I-01 | Muestra asignación, expediente, recomendaciones y fuente por sección; separa ausente confirmado, fuente no disponible y desconocido por proyección incompleta. |
| Catálogos y estudiantes | Coordinación | Administra catálogos, datos necesarios para asignaciones, cuentas y relaciones de grafo permitidas; no accede a expedientes, reportes ni evaluaciones. |
| Asignaciones | Coordinación, R-01 | Formulario de proyecto/estudiante/asesores; cupo consultado, resultado autoritativo de concurrencia y acción de actualizar datos si ya no hay plaza. |
| Expediente | Asesor asignado / Estudiante titular, D-01 | Asesor administra reportes/evaluaciones solo de estudiantes en sus asignaciones y conforme RD-06; cada estudiante consulta solo sus propios datos. Rúbrica legible por asesor solo en contexto de asignación autorizada. |
| Competencias/contactos | Estudiante / Coordinación, G-01 | Estudiante crea o quita su `TIENE_COMPETENCIA`; Coordinación administra `REQUIERE_COMPETENCIA`, `CONOCE_EGRESADO` y `VINCULADO_A`; `OFRECE_PROYECTO` es derivada y de solo lectura. |

La interfaz preserva datos de formulario al recibir rechazo, indica carga/vacío/error, presenta por separado secciones disponibles y no disponibles y ofrece reintentos seguros. Una respuesta parcial no se representa como completa. La baja respeta RD-07 e informa cuando se conserva historial.

## Propiedad de datos

| Fuente | Autoridad | Proyección permitida |
|---|---|---|
| PostgreSQL | UUID/tipo, identidad, estado, catálogos relacionales, empresa, proyecto y asignación. | Referencias mínimas hacia MongoDB/Neo4j. |
| MongoDB | Contenido nativo de expedientes, reportes, evaluaciones, criterios/versiones de rúbrica. | UUIDs canónicos de asignación/asesor/empresa/carrera como referencias; no copiar ni sobrescribir contenido. |
| Neo4j | `TIENE_COMPETENCIA`, `REQUIERE_COMPETENCIA`, `CONOCE_EGRESADO`, `VINCULADO_A`. | Nodos por UUID y etiqueta `egresado` derivada; `OFRECE_PROYECTO` se deriva en lectura de `proyecto_residencia.empresa_id` PG y no es contacto. |

No hay espejos completos. MongoDB y Neo4j conservan la autoridad de sus datos nativos; `pg_id` no reemplaza `_id` físico de Mongo ni el UUID canónico.

## Outbox, estados y reconciliación

1. En una transacción PostgreSQL se escriben entidad autoritativa y `outbox_events`. Si no hay commit, no se despacha nada.
2. La proyección no es automática: Coordinación ejecuta `POST /api/outbox/run` o `POST /api/outbox/reconcile`. El dispatcher reclama cada evento con `SELECT ... FOR UPDATE SKIP LOCKED` y mantiene la transacción/bloqueo PostgreSQL durante la aplicación idempotente; procesos concurrentes no reclaman la misma fila. Si el proceso cae, PostgreSQL libera el bloqueo y una fila `pending` o `processing` queda disponible para otro intento.
3. El evento conserva `pending`/`processing`/`processed`/`failed`, intentos, `available_at` y un código de error sin texto del servidor. Se permite el intento inicial más cuatro reintentos, con esperas de 1, 2, 4 y 8 segundos; después queda `failed` para revisión, no reintenta indefinidamente. No se afirma entrega exactamente una vez: los efectos externos deben tolerar repetición.
4. `GET /admin/sync/diff` compara IDs/proyecciones derivadas (referencias, nodos de identidad, `OFRECE_PROYECTO`) con PG. No declara drift por ausencia de contenido Mongo o relaciones nativas Neo4j.
5. La reconciliación es manual y restaura proyecciones derivadas faltantes; no borra expedientes Mongo huérfanos ni contenido nativo. Al despachar una baja de proyecto se quita la arista derivada `OFRECE_PROYECTO` y se retira su nodo solo si carece de relaciones, etiquetas adicionales y propiedades propias. Si un motor no está disponible, la reconciliación lo reporta y lo omite. No hay transacciones distribuidas ni microservicios.

## Contrato de estados y errores

Toda respuesta integrada incluye `request_id`, estado global, estado por fuente y error estable opcional (`code`, mensaje seguro, `retryable`, campos de validación). Esquema conceptual, no contrato OpenAPI final:

```json
{
  "request_id": "<correlation-id>",
  "operation_status": "partial",
  "sources": {
    "postgresql": {"status": "committed"},
    "mongodb": {"status": "pending"},
    "neo4j": {"status": "committed"}
  },
  "error": {"code": "projection_pending", "message": "Una proyección está pendiente.", "retryable": true}
}
```

`committed` significa todos los efectos requeridos confirmados; `partial`, dato primario guardado con secundaria pendiente/fallida o lectura incompleta; `failed`, el cambio autoritativo no se confirmó. Estado de escritura por fuente: `committed`, `pending`, `failed`; estado de lectura: `available`, `absent_confirmed`, `unavailable`, `unknown` (incluye proyección faltante). Solo respuesta exitosa de la fuente confirma ausencia; error/timeout nunca se devuelve como vacío.

## Operaciones preliminares y autorización de API

**Perfil integrado I-01.** `GET /api/profile/me` resuelve el estudiante desde la sesión; ningún parámetro selecciona una identidad ajena. La respuesta separa `postgresql`, `mongodb` y `neo4j` con un objeto `{status, data}` por fuente. PostgreSQL conserva la ficha y la asignación; MongoDB aporta el expediente aplicable sin crearlo durante la lectura; Neo4j aporta recomendaciones y afinidad válidas contra el catálogo relacional. Si una fuente o una dependencia falla, la operación puede quedar parcial sin descartar los demás resultados. La excepción de RD-14 solo permite el nombre y las competencias compartidas de compañeros activos en esta respuesta.

Las rutas son propuestas E3, no implementación. `CRUD` ocurre solo a través de API. P/M/G = PostgreSQL/MongoDB/Neo4j.

| Método / ruta preliminar | Bases | Propósito; UI | Integrada |
|---|---|---|---|
| `POST /api/auth/login`; `GET /api/auth/session`; `GET /api/auth/sessions`; `POST /api/auth/logout`; `POST /api/auth/sessions/revoke-others`; `POST /api/auth/password` | P | Login verifica credenciales y emite sesión solo en cookie; consultar cuenta `active`/`inactive`, rol y estados de sesiones propias `active`/`expired`/`revoked`, sin IDs; revocar sesión actual/u otras propias; cambiar contraseña propia. CSRF/origen en métodos inseguros. Login inválido, cuenta inactiva o sesión inválida: `401`. | No |
| `GET /health` | mínimo | Disponibilidad mínima sin datos personales ni detalles/secretos de motores; no requiere identidad. | No |
| `GET/POST /api/{recurso}`; `GET/PATCH/DELETE /api/{recurso}/{id}` (carreras, competencias, estudiantes, asesores, empresas, proyectos, asignaciones) | P | Coordinación administra catálogos, datos de asignación y asignaciones; Estudiante/Asesor solo leen su ficha y asignaciones propias/autorizadas. No es CRUD general por rol. | No |
| `GET/POST /api/asignaciones/{id}/expediente/reportes`; `GET/PUT/DELETE .../reportes/{reporte_id}` | M + refs P | Estudiante lee solo el suyo; Asesor gestiona reportes solo dentro de asignación actual autorizada (RD-06); Coordinación denegada. | Sí, autorización por objeto |
| `GET/POST .../reportes/{id}/evaluaciones`; `GET/PUT/DELETE .../evaluaciones/{eval_id}` | M + refs P | Asesor autorizado gestiona evaluación según asignación/RD-06; Estudiante solo consulta la propia; Coordinación denegada. | Sí, valida contexto |
| `GET /api/empresas/{id}/rubricas/versiones`; `POST /api/empresas/{id}/rubricas/versiones` | M + refs P | Coordinación lee catálogo y crea una nueva versión; no se modifica ni elimina una versión publicada (RD-09). Asesor solo lee la rúbrica de asignación autorizada. | Sí |
| `GET/POST /api/admin/cuentas`; `PATCH /api/admin/cuentas/{id}`; `POST /api/admin/cuentas/{id}/restablecimiento` | P | Solo Coordinación lee metadatos y aprovisiona, desactiva/reactiva e inicia restablecimiento; sin ver hashes, tokens o secretos. Usuario opera solo su propia contraseña/sesiones. | No |
| `GET/POST /api/grafo/relaciones/TIENE_COMPETENCIA`; `DELETE /api/grafo/relaciones/TIENE_COMPETENCIA/{origen}/{destino}` | G | Estudiante opera solo relación propia. | No |
| `GET/POST/DELETE /api/grafo/relaciones/{REQUIERE_COMPETENCIA,CONOCE_EGRESADO,VINCULADO_A}` | G | Coordinación administra solo estos tipos, validando tipos/extremos; Estudiante/Asesor no los mutan. | No |
| `GET /api/grafo/relaciones/OFRECE_PROYECTO` | G derivado de P | Lectura derivada; ninguna identidad lo escribe ni lo elimina por API de dominio. | No |
| Recomendación, afinidad, ruta de contacto y perfil de estudiante | P/M/G | Estudiante solo para UUID propio; Coordinación solo para la información administrativa permitida y no expediente/evaluación; Asesor según asignación actual. | Sí |
| `GET /admin/sync/diff`; `POST /admin/sync/run`; `POST /admin/sync/reconcile` | P/M/G según proyección | Solo clave API server-side para mantenimiento confiable; limitado a referencias/proyecciones derivadas. No CRUD humano ni acceso a contenido personal; no UI. | Sí |

Excepto el login (que valida credenciales y solo entrega la cookie) y el health mínimo, todas las rutas humanas aplican autenticación individual y autorización por defecto-denegado en el servidor, para cada operación y objeto; la UI nunca es control de acceso. Sin sesión válida o con sesión expirada/revocada: `401`; sesión válida sin permiso: `403`. La clave de servicio no se acepta como credencial de sesión humana. `/docs` y `/openapi.json` describen la API, pero no cubren navegación, formularios ni la UI funcional requerida.
