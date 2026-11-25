# Plan de implementación — F4: las tres bases desde cero

**Estado:** F3 cerrada. El 2026-11-25 el usuario dio autorización global: «te doy autorización de todo lo que preguntes, y decide a base de resultados las mejores decisiones hasta que termines todo». F4 se ejecuta sin nuevas puertas de aprobación; cada cierre de fase queda registrado con evidencia real.

## Objetivo

Crear desde cero, de forma idempotente y reproducible, las tres bases de RedResidencias UPCH con datos semilla coherentes, restricciones, validadores, índices, consultas representativas y pruebas ejecutadas. F4 no implementa API, UI ni el despachador de outbox; solo deja la tabla `outbox_events` y las primitivas de datos que F6 consumirá.

## Alcance

- `database/relational`: DDL, semilla, función transaccional de asignación, consultas y pruebas.
- `database/document`: validadores `$jsonSchema`, índices, semilla, consultas y pruebas.
- `database/graph`: restricciones, semilla con `MERGE`, consultas y pruebas.
- `scripts/bootstrap.py`: orquestador idempotente de las tres bases.
- `scripts/check_consistency.py`: verificador cruzado de identificadores.
- `docs/pruebas/evidencias/f4_*.md`: comandos y salidas reales.
- Actualización de `task.md`, `docs/estado.md` y `walkthrough.md`.

## Decisiones de implementación

1. **Herramientas nativas para DDL y semilla, Python para pruebas.** El bootstrap invoca `psql`, `mongosh` y `cypher-shell` dentro de los contenedores mediante `docker compose exec`, evitando dependencias de drivers para crear estructuras. Las pruebas usan `pytest` con Psycopg 3, PyMongo y el driver oficial de Neo4j para assertions, concurrencia y limpieza.
2. **Semilla determinista.** UUID fijos con esquema documentado en `database/README.md`; los mismos IDs en PostgreSQL, MongoDB y Neo4j. Los ejemplos de E2 siguen siendo ilustrativos.
3. **Idempotencia no destructiva por defecto.** `CREATE ... IF NOT EXISTS`, `INSERT ... ON CONFLICT`, `MERGE`, upserts por `pg_id` y `collMod`. `bootstrap.py --reset` elimina y recrea solo para pruebas locales; el modo por defecto conserva datos.
4. **Cupo en PostgreSQL.** Función `fn_crear_asignacion(...)` con `SELECT ... FOR UPDATE` sobre el proyecto, validación de estudiante `ACTIVO`, proyecto `ABIERTO`, máximo una asignación `ACTIVA` y conteo de cupo. Errores con SQLSTATE de dominio `RR001`–`RR004`. F6 la usará como primitiva transaccional del repositorio.
5. **Autenticación sembrada en F6.** F4 crea `cuenta_usuario` y `sesion_usuario` con sus restricciones, pero no inserta hashes de contraseña; el aprovisionamiento con Argon2id pertenece a F6.
6. **Pruebas aisladas.** PostgreSQL usa transacciones con rollback o fixtures con UUID de prueba; MongoDB usa `pg_id` de prueba y limpieza; Neo4j usa IDs `test-*` y `DETACH DELETE`. La semilla no se modifica.
7. **Neo4j Community no permite múltiples bases.** Las pruebas usan la base `neo4j` y limpian sus propios nodos/aristas.

## Datos semilla

| Entidad | ID | Valores |
|---|---|---|
| Carrera | `...0101` | Ingeniería Ambiental |
| Carrera | `...0102` | Ingeniería de Sistemas |
| Estudiante | `...0201` | Lucía Ramos, Ambiental, ACTIVO |
| Estudiante | `...0202` | Mateo Silva, Ambiental, ACTIVO |
| Estudiante | `...0203` | Ana Torres, Ambiental, EGRESADO |
| Asesor | `...0301` | Dra. Elena Vega, ACADEMICO |
| Asesor | `...0302` | Carlos Ríos, EMPRESARIAL, Horizonte |
| Asesor | `...0303` | Marta León, EMPRESARIAL, Andina |
| Empresa | `...0401` | Empresa Horizonte |
| Empresa | `...0402` | Empresa Andina |
| Proyecto | `...0501` | Seguimiento de manantiales, Horizonte, cupo 2, CERRADO, RESIDENCIA |
| Proyecto | `...0502` | Monitoreo de cuencas, Andina, cupo 2, ABIERTO, RESIDENCIA |
| Proyecto | `...0503` | Cartografía de cobertura vegetal, Horizonte, cupo 1, ABIERTO, SERVICIO_SOCIAL |
| Competencia | `...0601` | SIG |
| Competencia | `...0602` | Muestreo ambiental |
| Competencia | `...0603` | Teledetección |
| Competencia | `...0604` | Gestión de datos |
| Asignación | `...0701` | Lucía → Seguimiento, ACTIVA, asesores 0301 y 0302 |
| Asignación | `...0702` | Ana → Cartografía, FINALIZADA, asesores 0301 y 0302 |

Relaciones de grafo: Lucía y Mateo tienen SIG y muestreo; Ana tiene SIG y teledetección. Los proyectos requieren: Seguimiento SIG+gestión de datos; Monitoreo SIG+muestreo; Cartografía SIG+teledetección. Mateo conoce a Ana; Ana está vinculada a Andina; cada empresa ofrece sus proyectos. G-01 espera Monitoreo (2 coincidencias) antes que Cartografía (1) para Mateo, y ruta Mateo→Ana→Andina. I-01 espera el mismo orden para Lucía y a Mateo como compañero afín. El proyecto Seguimiento está CERRADO y conserva la asignación activa de Lucía: el cierre impide nuevas admisiones, no invalida el historial, y el backend filtra los cerrados al recomendar.

## Pruebas mínimas

- **Relacional:** FK inexistente, UNIQUE de matrícula, CHECK de cupo/asesor, unicidad parcial de asignación activa, cupo agotado, concurrencia por el último cupo (exactamente un commit), rollback explícito, outbox pendiente.
- **Documental:** expediente válido aceptado, documento inválido rechazado por `$jsonSchema`, `pg_id` duplicado rechazado, actualización anidada de reporte/evaluación, periodo inválido rechazado.
- **Grafo:** duplicado de `entidad.id` rechazado, `MERGE` idempotente, conteos por etiqueta/relación, ausencia de nodos huérfanos, dirección correcta, recomendación G-01 y ruta de contacto de longitud 2.
- **Cruzadas:** todo `pg_id` de Mongo existe en PostgreSQL; todo `entidad.id` de Neo4j existe en PostgreSQL; `OFRECE_PROYECTO` coincide con `proyecto_residencia.empresa_id`; referencias de evaluaciones resuelven; conteos mínimos (8 tablas de dominio, 2 colecciones, 6 etiquetas, 5 tipos de relación).

## Evidencia y aceptación

- `docs/pruebas/evidencias/f4_bootstrap.md` con la ejecución doble (idempotencia), la verificación cruzada y los conteos.
- `f4_postgresql.md`, `f4_documental.md`, `f4_grafo.md` y `f4_pruebas.md` con salidas reales de `pytest`, inspección y consultas nativas.
- Aceptación: desde un clon limpio, `docker compose up -d`, `python scripts/bootstrap.py` y `pytest database -v` dejan las tres bases listas y todas las pruebas pasan. Un fallo se corrige en código/modelo; no se debilita la prueba.
- Si una herramienta no está disponible o un comando falla dos veces, se documenta el bloqueo y se sigue con la mejor alternativa verificable, sin inventar salidas.
