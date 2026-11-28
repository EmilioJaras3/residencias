from __future__ import annotations
import os
from fpdf import FPDF

pdf = FPDF()
pdf.set_auto_page_break(auto=True, margin=15)
pdf.add_page()

def title(text):
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, text, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

def h2(text):
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, text, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(1)

def h3(text):
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 6, text, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(1)

def p(text):
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(190, 5, text)
    pdf.ln(2)

def bullet(text):
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(190, 5, "- " + text)

title("RedResidencias UPCH - Entregables del Proyecto Final")
p("Proyecto integrador de Bases de Datos - Universidad Politecnica de Chiapas")
p("Rama: fix/cierre-entrega-redresidencias | GitHub: https://github.com/EmilioJaras3/residencias")

h2("Los 8 entregables y su ubicacion en el repositorio")

deliverables = [
    ("7.1", "Propuesta de aplicacion", [
        "docs/propuesta.md - Nombre, descripcion, problema, usuarios, objetivo, alcance, operaciones, justificacion de las 3 bases y ejemplos de operaciones por modelo.",
    ]),
    ("7.2", "Modelado de datos", [
        "docs/modelos/conceptual.md - Modelo conceptual comun del dominio.",
        "docs/modelos/relacional.md - Modelo logico relacional: entidades, claves, cardinalidades.",
        "docs/modelos/documental.md - Modelo documental: colecciones, anidamiento, validaciones.",
        "docs/modelos/grafo.md - Modelo de grafo: etiquetas, relaciones, direccion.",
        "docs/modelos/diccionario_datos.md - Diccionario de datos y reglas del dominio.",
        "docs/modelos/reglas_dominio.md - Reglas RD-01 a RD-14 y matriz de permisos.",
    ]),
    ("7.3", "Arquitectura y seleccion tecnologica", [
        "docs/arquitectura.md - Diagrama de arquitectura, responsabilidades, fuente de verdad, estrategia de sincronizacion.",
        "docs/decisiones-tecnologicas.md - Matriz de comparacion y decisiones por componente.",
    ]),
    ("7.4", "Implementacion de las 3 bases", [
        "database/relational/schema/001_schema.sql - Tablas, claves, restricciones.",
        "database/relational/schema/002_indexes.sql - Indices justificados.",
        "database/relational/schema/003_functions.sql - Funcion fn_crear_asignacion transaccional.",
        "database/relational/data/seed.sql - Semilla determinista (2 carreras, 3 estudiantes, 3 asesores, 2 empresas, 3 proyectos, 4 competencias, 2 asignaciones).",
        "database/relational/queries/ - Consultas de cupo, historial, outbox, crear asignacion.",
        "database/document/validators/expediente.js - Validador $jsonSchema estricto.",
        "database/document/validators/catalogo_rubricas.js - Validador de catalogo de rubricas.",
        "database/document/data/seed.js - Semilla documental (2 expedientes, 2 catalogos).",
        "database/graph/schema/constraints.cypher - Restriccion de unicidad entidad.id.",
        "database/graph/data/seed.cypher - Semilla de grafo (12 nodos, 17 relaciones).",
        "scripts/bootstrap.py - Bootstrap idempotente (--reset opcional).",
        "scripts/check_consistency.py - Verificacion cruzada de identificadores.",
    ]),
    ("7.5", "Catalogo de operaciones y consultas", [
        "docs/catalogo-operaciones.md - Catalogo OP-REL/DOC/GRA/INT con casos normal, limite y error.",
        "scripts/run_catalog.py - 19 operaciones directas (19/19 OK).",
        "scripts/run_catalog_api.py - 10 operaciones contra la API (10/10 OK).",
        "docs/pruebas/evidencias/f5_catalogo.json - Evidencia JSON del catalogo directo.",
        "docs/pruebas/evidencias/f7_catalogo_api.json - Evidencia JSON del catalogo contra API.",
    ]),
    ("7.6", "Backend y API", [
        "backend/main.py - Aplicacion FastAPI con routers, middleware, rate limiting.",
        "backend/controllers/ - 11 routers: auth, students, advisors, companies, projects, assignments, expedientes, rubrics, graph, outbox, health.",
        "backend/services/ - auth.py (Argon2id, sesiones), outbox.py (diff, run, reconcile).",
        "backend/repositories/ - relational/, document/, graph/ (repos por motor).",
        "backend/models.py - Modelos Pydantic (StudentIn, ProjectIn, AssignmentCreate, etc.).",
        "backend/security.py - Hashing, tokens, CSRF.",
        "backend/db.py - Conexiones por motor (thread-local PG, MongoClient, Neo4j driver).",
        "docs/api/openapi.json - Contrato OpenAPI exportado.",
    ]),
    ("7.7", "Aplicacion e integracion", [
        "frontend/src/App.vue - Shell con fondo 3D (Three.js).",
        "frontend/src/views/Landing.vue - Landing scrollytelling (GSAP, ScrollTrigger).",
        "frontend/src/views/Dashboard.vue - Dashboard por rol con tabs, navbar sticky.",
        "frontend/src/views/Login.vue - Login con validacion.",
        "frontend/src/components/ - Students, Projects, Assignments, Expedientes, Recommendations, Outbox, Profile.",
        "frontend/src/api.ts - Cliente HTTP con CSRF.",
        "Flujo integrado: crear asignacion -> expediente en Mongo + arista en Neo4j.",
    ]),
    ("7.8", "Pruebas, documentacion y despliegue", [
        "tests/unit/ - 12 tests (auth + diff con mocks).",
        "tests/integration/ - 8 tests (API contra BD real).",
        "tests/e2e/ - 9 tests (Playwright UI).",
        "database/relational/tests/ - 13 tests (FK, unicidad, checks, concurrencia).",
        "database/document/tests/ - 9 tests (validadores, rechazos, actualizacion anidada).",
        "database/graph/tests/ - 8 tests (restriccion, MERGE, G-01, ruta).",
        "database/tests/ - 8 tests (coherencia cruzada).",
        "README.md - Instrucciones de instalacion y ejecucion.",
        ".env.example - Variables de entorno sin credenciales.",
        "docker-compose.yml - 3 motores con healthchecks.",
        "Dockerfile.backend - Imagen Docker del backend.",
        ".github/workflows/ci.yml - CI/CD con GitHub Actions.",
        "docs/pruebas/evidencias/ - Evidencias reales (F0, F4, F5, F7).",
    ]),
]

for num, name, files in deliverables:
    h2(f"Entregable {num} - {name}")
    for f in files:
        bullet(f)
    pdf.ln(1)

h2("Resumen de pruebas")
p("56 casos Python (38 de base + 8 de integracion + 6 unitarios + 4 E2E) + 12 E2E Playwright = 68 pruebas totales. "
  "Catologo directo: 19/19 OK. Catologo contra API: 10/10 OK. "
  "Concurrencia: 2 solicitudes simultaneas -> 1 commit + 1 rechazo RR001. "
  "Falla parcial: Neo4j detenido -> diff detecta -> reconcile repara -> diff limpio. "
  "Rendimiento: p95 <= 236 ms (recomendacion), <= 189 ms (diff).")

h2("Estructura del repositorio")
p("proyecto/\n"
  "  docs/ (propuesta, modelos, arquitectura, decisiones, api, pruebas, evidencias)\n"
  "  database/ (relational, document, graph, tests)\n"
  "  backend/ (controllers, services, repositories, config, db, deps, main, models, security)\n"
  "  frontend/ (Vue 3 + Vite, components, views, router)\n"
  "  tests/ (unit, integration, e2e)\n"
  "  scripts/ (bootstrap, check_consistency, run_catalog, seed_accounts, etc.)\n"
  "  .env.example, docker-compose.yml, Dockerfile.backend, README.md")

h2("Repositorio y rama")
p("GitHub: https://github.com/EmilioJaras3/residencias\n"
  "Rama: fix/cierre-entrega-redresidencias\n"
  "Ultimo commit: 5afbcd3 (docs: add risk analysis PDF)")

pdf.output("docs/entregables_proyecto.pdf")
print("PDF generado: docs/entregables_proyecto.pdf")
import os
print("Tamano:", os.path.getsize("docs/entregables_proyecto.pdf"), "bytes")
