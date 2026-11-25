# Decisiones tecnológicas — E3

**Estado:** selección documental de F3; no se instalaron paquetes ni se fijaron versiones. Se conserva Python/FastAPI, PostgreSQL, MongoDB y Neo4j como punto de partida del encargo. La interfaz funcional completa quedó autorizada el 2026-11-24; el stack de UI aquí propuesto no reemplaza aprobación E3.

## Método de comparación

Estimación de proyecto para una persona y fecha límite 2026-11-27. Cada criterio puntúa 1 (menor ajuste) a 5 (mayor ajuste); no son benchmarks ni resultados ejecutados. El puntaje ponderado es la suma `puntaje × peso / 100`.

| Criterio | Peso |
|---|---:|
| Documentación y mantenimiento oficial del componente/driver | 25% |
| Curva de aprendizaje en el proyecto | 20% |
| Encaje con ejecución local en Docker | 15% |
| Tiempo restante hasta la entrega | 20% |
| Soporte y facilidad de diagnóstico | 20% |

En UI, el primer criterio mide madurez de documentación/ecosistema en vez de driver. En las bases mide si el driver es oficial del proveedor o tiene documentación/mantenimiento verificable. Las valoraciones son supuestos técnicos comparativos que se revisan al iniciar implementación.

## Matriz ponderada

| Componente / alternativa | Doc./mantenimiento | Aprendizaje | Docker local | Plazo | Soporte | Total / 5 |
|---|---:|---:|---:|---:|---:|---:|
| UI: Vue 3 + TypeScript + Vite | 5 | 4 | 5 | 5 | 5 | **4.80** |
| UI: React + TypeScript + framework | 5 | 3 | 5 | 3 | 5 | 4.20 |
| UI: HTML/CSS/JS sin framework | 4 | 4 | 5 | 3 | 4 | 3.95 |
| API: FastAPI (base del encargo) | 5 | 4 | 5 | 5 | 5 | **4.80** |
| API: Flask | 4 | 4 | 5 | 4 | 4 | 4.15 |
| API: Django REST Framework | 5 | 3 | 4 | 3 | 5 | 4.05 |
| PostgreSQL: Psycopg 3 síncrono | 4 | 4 | 5 | 5 | 5 | **4.55** |
| PostgreSQL: asyncpg | 3 | 3 | 5 | 3 | 3 | 3.30 |
| MongoDB: PyMongo `MongoClient` síncrono | 5 | 5 | 5 | 5 | 5 | **5.00** |
| MongoDB: PyMongo `AsyncMongoClient` | 5 | 3 | 5 | 3 | 5 | 4.20 |
| MongoDB: Motor | 1 | 4 | 5 | 2 | 2 | 2.60 |
| Neo4j: driver oficial síncrono | 5 | 4 | 5 | 5 | 5 | **4.80** |
| Neo4j: driver oficial asíncrono | 5 | 3 | 5 | 3 | 5 | 4.20 |

Los puntajes de alternativas son evaluación de este proyecto, no afirmaciones de que un producto sea más rápido. Se favorece una sola forma síncrona de acceso a las tres bases para mantener rutas y repositorios directos, junto con Vue para estructurar los estados de UI. FastAPI permite tanto operaciones síncronas como asíncronas; el equipo debe mantener coherencia y no bloquear una ruta `async` con I/O síncrono.

## Selección por componente

| Componente | Elección E3 | Razón y trade-off |
|---|---|---|
| UI | Vue 3 + TypeScript + Vite; HTML semántico y CSS del proyecto, sin kit visual adicional. | Vue ofrece componentes y plantillas para navegación, formularios y estados repetibles. Su guía documenta soporte de TypeScript y el scaffolder oficial produce una plantilla Vite con TypeScript. Vite tiene plantilla `vue-ts`. React sigue siendo viable, pero su guía actual recomienda un framework para aplicaciones nuevas completas; elegirlo añadiría otra decisión de framework/routing dentro de este plazo. JavaScript sin framework reduce setup, pero traslada a código propio el estado compartido de formularios, errores, navegación y perfil integrado. Trade-off: habrá que mantener toolchain Node para desarrollo/compilación y revisar compatibilidad al instalar. [Vue TypeScript](https://vuejs.org/guide/typescript/overview), [Vue introduction](https://vuejs.org/guide/introduction.html), [Vite guide](https://vite.dev/guide/), [React: start a new project](https://react.dev/learn/start-a-new-react-project). |
| API | Python + FastAPI REST, conservado desde el encargo; sesión individual para UI y clave de entorno solo para mantenimiento máquina a máquina. | Genera OpenAPI; `/docs` documenta el contrato, no sustituye UI. FastAPI puede servir assets bajo mismo origen. Cookie `HttpOnly`/`Secure` con `SameSite` explícito mantiene el token fuera del JavaScript; las rutas humanas autorizan server-side y las rutas de sync exigen la clave separada. [FastAPI first steps](https://fastapi.tiangolo.com/tutorial/first-steps/), [FastAPI frontend](https://fastapi.tiangolo.com/tutorial/frontend/), [FastAPI Response Cookies](https://fastapi.tiangolo.com/advanced/response-cookies/). |
| PostgreSQL | Psycopg 3 `Connection` síncrono. | Es un adaptador PostgreSQL para Python con documentación mantenida, interfaz DB-API y soporte de parámetros; ofrece operaciones async, pero se elige sync para alinear con `MongoClient` y el driver Neo4j síncronos y reducir mezcla de estilos. No se afirma que Psycopg sea mantenido por el proyecto PostgreSQL. [Psycopg 3](https://www.psycopg.org/psycopg3/docs/), [installation/support](https://www.psycopg.org/psycopg3/docs/basic/install.html). |
| MongoDB | Driver oficial PyMongo, `MongoClient` síncrono. | MongoDB documenta PyMongo como su driver oficial y recomendado para Python. `Motor` no se selecciona: la documentación oficial indica que quedó deprecated el 2026-05-14 y recomienda migrar a PyMongo Async. Se elige el cliente sync para no mezclar async dentro del mismo backend; la documentación actual conserva ejemplos sync y async. [PyMongo documentation](https://www.mongodb.com/docs/languages/python/pymongo-driver/current/), [Motor migration/deprecation](https://www.mongodb.com/docs/languages/python/pymongo-driver/current/reference/migration/). |
| Neo4j | Driver oficial Neo4j para Python, API síncrona. | Driver oficial del proveedor, con consultas Cypher parametrizadas. La documentación actual del driver 6.x lista compatibilidad con servidores Neo4j 2026.x y Python desde 3.10; el servidor F0 registrado es Neo4j 2026.10.2. Se prefiere sync para conservar el mismo flujo del resto de repositorios y dado el alcance local. [Python Driver Manual](https://neo4j.com/docs/python-manual/current/), [installation and compatibility](https://neo4j.com/docs/python-manual/current/install/). |
| Pruebas | `pytest` para API/modelo de servicios y Playwright Test para flujos de navegador. | `pytest` coincide con el encargo y permite separar comprobaciones por test; Playwright cubre interacción real UI, formularios, estados y vistas en navegadores. La selección de Playwright es para pruebas posteriores, no se instaló ni ejecutó en F3. [pytest documentation](https://docs.pytest.org/en/stable/), [Playwright Test](https://playwright.dev/docs/intro). |
| Empaquetado local | Assets Vite servidos por FastAPI; mantener Docker Compose existente solo para las bases durante F0/F3. | Una UI y una API de aplicación, sin microservicio o contenedor adicional elegido por F3. La guía Vite actual requiere Node.js 20.19+ o 22.12+; confirmar una versión compatible en la implementación, sin fijarla aquí. La guía FastAPI ofrece montaje de frontend estático. [Vite compatibility](https://vite.dev/guide/), [FastAPI frontend](https://fastapi.tiangolo.com/tutorial/frontend/). |

Las rutas de FastAPI que llamen drivers síncronos deberán ser funciones `def` (FastAPI las ejecuta en su pool de hilos) o mover explícitamente el I/O fuera del event loop; no llamar un cliente sync directamente dentro de una ruta `async`. [FastAPI async/concurrency](https://fastapi.tiangolo.com/async/).

## Alcance de UI seleccionada

La UI cubre Estudiante, Coordinación y Asesor mediante cuentas individuales aprobadas en E2, con vistas acordes a sus permisos y navegación responsive. Ofrece formularios y consultas R-01, D-01, G-01 e I-01 sobre API; la UI puede ocultar acciones no permitidas, pero solo el servidor las autoriza. Estudiante se limita a recursos propios; Asesor a estudiantes/asignaciones autorizados por RD-06; Coordinación a catálogos, asignaciones, metadatos administrativos de cuenta y relaciones de grafo explícitas, sin acceso general a expedientes/reportes/evaluaciones.

El §51 del encargo maestro exige además una clave API compartida por entorno: se mantiene como secreto solo server-side para llamadas confiables máquina a máquina a `/admin/sync/diff`, `/admin/sync/run` y `/admin/sync/reconcile`. No se envía desde UI ni concede acceso de usuario, CRUD humano o lectura de documentos personales; tampoco omite RD-14. La configuración usa variable de entorno del servidor, nunca `VITE_*`, URL, logs o un endpoint de revelación. FastAPI documenta `APIKeyHeader` como patrón de extracción para esos endpoints. [FastAPI: APIKeyHeader](https://fastapi.tiangolo.com/reference/security/).

La UI autentica cuentas aprovisionadas individualmente. FastAPI crea una sesión opaca, revocable y con expiración, guarda solo el digest del token en PostgreSQL y emite el token solo en cookie same-origin `HttpOnly`, `Secure`, `SameSite=Lax`. Contraseñas se almacenan solo como hash adaptativo seguro, según RD-13. No se usan localStorage/sessionStorage, parámetros URL, logs o variables de frontend para token, secretos o clave API. Las peticiones inseguras usan protección CSRF y validación de origen; todas verifican sesión y autorización actual por rol/operación/objeto en servidor. OWASP documenta gestión de autorización, sesión y CSRF; Vite advierte que variables expuestas al bundle no son secretos. [OWASP: Authorization](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html), [OWASP: Session Management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html), [OWASP: CSRF Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html), [Vite: env variables and secret protection](https://vite.dev/guide/env-and-mode.html). No se implementó ni se instaló nada en F3.

## Compatibilidad y versiones

Fuentes oficiales consultadas el 2026-11-25. No se fijan versiones de paquetes, Node, Python ni drivers en E3. Antes de instalar, contrastar la versión local de Python/Node, PostgreSQL 16.13, MongoDB 8.0.38 y Neo4j 2026.10.2 con las matrices de compatibilidad vigentes; registrar la selección reproducible en el plan de dependencias de implementación. Vite documenta Node 20.19+ o 22.12+ en la guía actual; el driver Neo4j 6.x documenta Python >=3.10 y compatibilidad con servidor 2026.x. No se realizaron instalaciones ni pruebas de compatibilidad en esta fase.
