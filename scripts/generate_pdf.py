from __future__ import annotations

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

title("RedResidencias UPCH - Documentacion completa del proyecto")

p("Aplicacion web para gestionar residencias profesionales y servicio social. "
  "Una sola aplicacion conectada por API a tres repositorios especializados: "
  "PostgreSQL (fuente de verdad), MongoDB (expedientes y rubricas) y Neo4j (competencias y contactos). "
  "Desarrollado como proyecto integrador de Ingenieria de Datos en la Universidad Politecnica de Chiapas.")

h2("1. Objetivo")
p("Permitir que estudiantes, asesores y coordinacion gestionen residencias profesionales "
  "y servicio social con trazabilidad entre identidad, expedientes documentales y red de contactos, "
  "manteniendo coherencia entre tres bases de datos heterogeneas mediante un outbox transaccional.")

h2("2. Stack tecnologico")
bullet("Backend: FastAPI (Python 3.13), Psycopg 3, PyMongo, driver oficial de Neo4j.")
bullet("Frontend: Vue 3 + TypeScript + Vite, Three.js (fondo 3D), GSAP + ScrollTrigger (scrollytelling).")
bullet("Bases: PostgreSQL 16.13, MongoDB 8.0.38, Neo4j 2026.10.2 Community.")
bullet("Pruebas: pytest (56 casos: 38 de base + 8 de API + 4 E2E Playwright + 6 unitarios).")
bullet("Infraestructura: Docker Compose aislado, puertos 55433/57018/57688/8001/5173.")
bullet("CI/CD: GitHub Actions (pytest + build frontend).")
bullet("Repositorio: https://github.com/EmilioJaras3/residencias")

h2("3. Arquitectura")
p("Capas: UI (Vue) -> REST API (FastAPI) -> servicios -> repositorios por motor -> bases. "
  "PostgreSQL es la fuente de verdad de identidad, catalogo, estado de asignacion y outbox. "
  "MongoDB guarda expedientes y rubricas versionadas. Neo4j guarda competencias y contactos. "
  "La proyeccion a bases derivadas se hace mediante un outbox transaccional con diff, run y reconcile. "
  "Autenticacion: Argon2id, sesiones revocables en BD, cookie HttpOnly same-origin, CSRF double-submit, "
  "RBAC por rol (ESTUDIANTE, COORDINACION, ASESOR).")

h2("4. Bases de datos")
h3("4.1 PostgreSQL - 11 tablas")
p("identidad, carrera, empresa, competencia, estudiante, asesor, proyecto_residencia, "
  "asignacion, cuenta_usuario, sesion_usuario, outbox_events. "
  "Funcion fn_crear_asignacion con SELECT ... FOR UPDATE, validacion de cupo, unicidad activa "
  "(indice parcial) y errores de dominio RR001 (cupo agotado), RR002 (asignacion duplicada), "
  "RR003 (proyecto cerrado/inexistente), RR004 (estudiante/asesor invalido). "
  "17 FK, 20 checks nombrados, 26 indices.")
h3("4.2 MongoDB - 2 colecciones")
p("expediente y catalogo_rubricas con validadores $jsonSchema estrictos "
  "(validationAction: error, validationLevel: strict, additionalProperties: false) e indices unicos por pg_id. "
  "Actualizacion anidada con arrayFilters para editar evaluaciones sin alterar las demas.")
h3("4.3 Neo4j - 6 etiquetas, 5 relaciones")
p("Restriccion de unicidad sobre entidad.id. Etiquetas: entidad, estudiante, egresado, empresa, "
  "proyecto_residencia, competencia. Relaciones: TIENE_COMPETENCIA, REQUIERE_COMPETENCIA, "
  "CONOCE_EGRESADO, VINCULADO_A, OFRECE_PROYECTO. Semilla: 12 entidades, 17 relaciones.")

h2("5. Interfaz web")
p("Landing scrollytelling en / con fondo 3D (Three.js, 1800 particulas rotando), hero animado con GSAP, "
  "seccion de 6 features que se revelan al hacer scroll (ScrollTrigger), grid de los 3 motores. "
  "Dashboard en /app con glassmorphism, topbar con logo RR, tabs por modulo, validacion y estados de carga. "
  "Login con card centrada, loading state y manejo de error. Estilos: variables CSS, gradientes radial, "
  "backdrop-filter blur, botones con gradiente y hover.")

h2("6. API REST")
p("CRUD por base (estudiantes, asesores, empresas, proyectos, asignaciones, expedientes, rubricas), "
  "endpoints integrados, outbox (list, run, diff, reconcile), recomendacion por competencias, "
  "ruta de contacto, health, paginacion (limit/offset), rate limiting (120 req/min por IP), "
  "logging estructurado. OpenAPI exportado en docs/api/openapi.json.")

h2("7. Pruebas")
p("56 casos: 38 de base (13 relacionales, 9 documentales, 8 de grafo, 8 de coherencia) + "
  "6 unitarios (auth, diff con mocks) + 8 de integracion API + 4 E2E Playwright (login, tabs, "
  "crear estudiante via UI, recomendacion). Catologos: 19/19 directo, 10/10 contra la API. "
  "Incluye concurrencia por ultimo cupo, rollback explicito, falla parcial y reconciliacion, "
  "rendimiento basico (p95 <= 236 ms).")

h2("8. Semilla de datos")
p("2 carreras, 3 estudiantes (Lucia ACTIVO, Mateo ACTIVO, Ana EGRESADO), 3 asesores, 2 empresas, "
  "3 proyectos (Seguimiento CERRADO, Monitoreo ABIERTO, Cartografia ABIERTO), 4 competencias, "
  "2 asignaciones (Lucia->Seguimiento ACTIVA, Ana->Cartografia FINALIZADA). "
  "Grafo: Lucia y Mateo tienen SIG y muestreo; Ana tiene SIG y teledeteccion. "
  "Proyectos requieren: Seguimiento SIG+gestion, Monitoreo SIG+muestreo, Cartografia SIG+teledeteccion. "
  "Mateo conoce a Ana; Ana vinculada a Andina. G-01: Monitoreo (2 coincidencias) antes que Cartografia (1).")

h2("9. Puesta en marcha")
p("1. docker compose up -d --wait\n"
  "2. python -m venv .venv && pip install -r requirements-dev.txt\n"
  "3. python scripts/bootstrap.py\n"
  "4. python scripts/seed_accounts.py\n"
  "5. python scripts/check_consistency.py\n"
  "6. uvicorn backend.app.main:app --port 8001\n"
  "7. cd frontend && npm install && npm run dev\n"
  "Frontend: http://localhost:5173 | API: http://127.0.0.1:8001 | Docs: /docs")

h2("10. Credenciales de demostracion")
p("Contrasena para todas: RedResidencias2026! (configurable con SEED_PASSWORD)\n"
  "coordinacion@redresidencias.upch (COORDINACION)\n"
  "lucia@, mateo@, ana@redresidencias.upch (ESTUDIANTE)\n"
  "asesora@, asesor.horizonte@, asesora.andina@redresidencias.upch (ASESOR)")

h2("11. Evidencias")
p("docs/pruebas/evidencias/: f0_versiones.md, f4_bootstrap.md, f4_postgresql.md, f4_documental.md, "
  "f4_grafo.md, f4_pruebas.md, f5_catalogo.json, f7_falla_parcial.json, f7_rendimiento.json, "
  "f7_catalogo_api.json, f7_informe_final.md. OpenAPI: docs/api/openapi.json.")

h2("12. Skills utilizadas")
p("frontend-design (rediseño visual), find-skills (busqueda de skills de scroll/3D), "
  "generate_image (intento fallido por saldo). El resto fue ingenieria directa: backend, pruebas, "
  "scripts, DDL, validadores, documentacion y PDF.")

h2("13. Fases del proyecto")
p("F0: Entorno (Docker, versiones). F1: Propuesta (4 casos de uso). F2: Modelado (3 motores, RD-01 a RD-14). "
  "F3: Arquitectura (capas, outbox, decisiones). F4: Bases (DDL, validadores, semilla, 38 pruebas). "
  "F5: Catalogo (19 operaciones). F6: Backend + UI (FastAPI, Vue, auth, OpenAPI). "
  "F7: Integracion (falla parcial, rendimiento, E2E, informe final).")

h2("14. Referencias")
p("[1] PostgreSQL docs: https://www.postgresql.org/docs/\n"
  "[2] MongoDB manual: https://www.mongodb.com/docs/manual/\n"
  "[3] Neo4j docs: https://neo4j.com/docs/\n"
  "[4] FastAPI: https://fastapi.tiangolo.com/\n"
  "[5] Vue 3: https://vuejs.org/guide/\n"
  "[6] Fowler, Polyglot Persistence: https://martinfowler.com/bliki/PolyglotPersistence.html\n"
  "[7] Richardson, Transactional Outbox: https://microservices.io/patterns/data/transactional-outbox.html\n"
  "[8] Kleppmann, Designing Data-Intensive Applications, O'Reilly, 2017\n"
  "[9] Richardson, Microservices Patterns, Manning, 2018\n"
  "[10] Newman, Building Microservices, 2nd ed., O'Reilly, 2021")

pdf.output("docs/RedResidencias_UPCH.pdf")
print("PDF generado: docs/RedResidencias_UPCH.pdf")
