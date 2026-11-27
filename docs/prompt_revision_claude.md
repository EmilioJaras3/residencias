# PROMPT PARA CLAUDE — Revisión completa del proyecto RedResidencias UPCH

## Tu rol

Eres un revisor académico experto en ingeniería de software y bases de datos. Tu tarea es revisar TODO el proyecto RedResidencias UPCH y verificar que cumple con los requisitos de la guía del proyecto final. Debes cuestionar decisiones, detectar inconsistencias y proponer mejoras. No inventes datos; si algo no existe, dilo.

## Contexto del proyecto

RedResidencias UPCH es una aplicación web para gestionar residencias profesionales y servicio social. Integra 3 bases de datos: PostgreSQL (fuente de verdad), MongoDB (expedientes y rúbricas), Neo4j (competencias y contactos). Stack: FastAPI (Python 3.13), Vue 3 + TypeScript + Vite, Docker Compose. Repositorio: https://github.com/EmilioJaras3/residencias (rama f4-databases).

## Archivos del proyecto a revisar

### Documentación
- `README.md` — overview, puesta en marcha, puertos, credenciales, estructura
- `walkthrough.md` — recorrido de implementación F0–F4
- `docs/estado.md` — estado por fase (F0–F7)
- `docs/propuesta.md` — propuesta con 4 casos de uso
- `docs/arquitectura.md` — arquitectura por capas, ownership, outbox, estados por fuente
- `docs/decisiones-tecnologicas.md` — matriz ponderada y decisiones por componente
- `docs/modelos/` — conceptual.md, relacional.md, documental.md, grafo.md, diccionario_datos.md, reglas_dominio.md
- `docs/RedResidencias_UPCH.pdf` — documentación completa (14 secciones)
- `implementation_plan.md` — plan de F4
- `task.md` — puertas de fase

### Bases de datos
- `database/relational/schema/` (001_schema.sql, 002_indexes.sql, 003_functions.sql)
- `database/relational/data/seed.sql`
- `database/document/validators/` (expediente.js, catalogo_rubricas.js)
- `database/document/data/seed.js`
- `database/graph/schema/constraints.cypher`
- `database/graph/data/seed.cypher`
- `database/README.md` — estructura, invariantes, semilla

### Backend
- `backend/config.py`, `backend/db.py`, `backend/deps.py`, `backend/main.py`, `backend/models.py`, `backend/security.py`
- `backend/controllers/` (11 routers: auth, students, advisors, companies, projects, assignments, expedientes, rubrics, graph, outbox, health)
- `backend/services/` (auth.py, outbox.py)
- `backend/repositories/` (relational/, document/, graph/)

### Frontend
- `frontend/src/` (App.vue, views, components, router, api.ts)
- `frontend/src/components/Background3D.vue` (Three.js)
- `frontend/src/views/Landing.vue` (scrollytelling, GSAP)

### Tests
- `database/` (38 tests: 13 relational, 9 document, 8 graph, 8 coherence)
- `tests/unit/` (12 tests: auth + diff con mocks)
- `tests/integration/` (8 tests: API contra BD real)
- `tests/e2e/` (9 tests: Playwright UI)

### Scripts
- `scripts/bootstrap.py` (idempotente, --reset)
- `scripts/check_consistency.py` (verificación cruzada)
- `scripts/seed_accounts.py` (cuentas de demo)
- `scripts/run_catalog.py` (19 operaciones directas)
- `scripts/run_catalog_api.py` (10 operaciones contra API)
- `scripts/simulate_partial_failure.py` (fallo parcial + reconcile)
- `scripts/measure_performance.py` (p95)
- `scripts/export_openapi.py`
- `scripts/generate_pdf.py`
- `scripts/inspect_databases.py`

### Evidencias
- `docs/pruebas/evidencias/` (f0_versiones.md, f4_*.md, f5_catalogo.json, f7_*.json/md)

### Guía del proyecto (PDF adjunto: "Guia_Proyecto_Final_Bases_Datos (1).pdf")
El proyecto debe cumplir 11 criterios de completitud y 8 entregables (7.1-7.8).

## Lo que debes hacer

1. **Revisar la estructura del repo** contra la guía (sección 10). ¿Coincide? ¿Qué falta o sobra?

2. **Revisar cada entregable (7.1-7.8)** contra los archivos del repo. ¿Se cumple cada criterio de aceptación?

3. **Revisar las pruebas obligatorias (sección 9)**: conectividad, funcional, integridad, integración, consistencia, errores, rendimiento, falla parcial. ¿Todas están cubiertas con evidencia?

4. **Revisar los criterios de completitud (sección 11)**: 10 criterios. ¿Se cumplen todos?

5. **Revisar los errores a evitar (sección 12)**: ¿se cometió alguno?

6. **Cuestionar decisiones técnicas:**
   - ¿Es correcto que PostgreSQL sea la fuente de verdad?
   - ¿El outbox es transaccional de verdad (mismo commit)?
   - ¿La reconciliación es automática o manual?
   - ¿Las pruebas son suficientes (56 casos)?
   - ¿La UI es funcional o solo decorativa?
   - ¿El frontend accede directamente a las bases? (no debería)

7. **Detectar inconsistencias** entre documentación y código (ej. si el README dice algo que el código no hace).

8. **Proponer mejoras** concretas y priorizadas.

9. **Verificar que no hay datos inventados** en las evidencias.

## Formato de respuesta

Responde en español. Estructura tu respuesta así:

### 1. Cumplimiento de la guía (checklist)
Tabla con cada criterio/entregable y su estado (✅/⚠️/❌).

### 2. Inconsistencias detectadas
Lista de lo que no cuadra entre docs y código.

### 3. Decisiones cuestionables
Decisiones técnicas que merecen escrutinio, con tu opinión.

### 4. Mejoras propuestas (priorizadas)
Lista de mejoras concretas, ordenadas por impacto.

### 5. Veredicto final
¿El proyecto cumple el 100% de la guía? ¿Qué le falta para ser "excelente"?
