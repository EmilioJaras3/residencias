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

def p(text):
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(190, 5, text)
    pdf.ln(2)

def bullet(text):
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(190, 5, "- " + text)

title("RedResidencias UPCH - Documentacion del proyecto")

p("Aplicacion web para gestionar residencias profesionales y servicio social. "
  "Una sola aplicacion conectada por API a tres repositorios especializados: "
  "PostgreSQL (fuente de verdad), MongoDB (expedientes y rubricas) y Neo4j (competencias y contactos).")

h2("1. Objetivo")
p("Permitir que estudiantes, asesores y coordinacion gestionen residencias y servicio social "
  "con trazabilidad entre identidad, expedientes documentales y red de contactos, "
  "manteniendo coherencia entre tres bases de datos heterogeneas.")

h2("2. Stack tecnologico")
bullet("Backend: FastAPI (Python 3.13), Psycopg 3, PyMongo, driver Neo4j.")
bullet("Frontend: Vue 3 + TypeScript + Vite.")
bullet("Bases: PostgreSQL 16.13, MongoDB 8.0.38, Neo4j 2026.10.2 Community.")
bullet("Pruebas: pytest (46 casos de base + 8 de API + 4 E2E Playwright).")
bullet("Infraestructura: Docker Compose aislado, puertos 55433/57018/57688/8001/5173.")

h2("3. Arquitectura")
p("Capas: UI (Vue) -> REST API (FastAPI) -> servicios -> repositorios por motor -> bases. "
  "PostgreSQL es la fuente de verdad de identidad, catalogo, estado de asignacion y outbox. "
  "MongoDB guarda expedientes y rubricas versionadas. Neo4j guarda competencias y contactos. "
  "La proyeccion a bases derivadas se hace mediante un outbox transaccional con diff, run y reconcile.")

h2("4. Bases de datos")
h2("4.1 PostgreSQL")
p("11 tablas: identidad, carrera, empresa, competencia, estudiante, asesor, proyecto_residencia, "
  "asignacion, cuenta_usuario, sesion_usuario, outbox_events. Funcion fn_crear_asignacion con "
  "SELECT ... FOR UPDATE, validacion de cupo, unicidad activa y errores de dominio RR001-RR004.")
h2("4.2 MongoDB")
p("Colecciones expediente y catalogo_rubricas con validadores $jsonSchema estrictos "
  "(validationAction: error, validationLevel: strict) e indices unicos por pg_id.")
h2("4.3 Neo4j")
p("Restriccion de unicidad sobre entidad.id. Etiquetas: entidad, estudiante, egresado, empresa, "
  "proyecto_residencia, competencia. Relaciones: TIENE_COMPETENCIA, REQUIERE_COMPETENCIA, "
  "CONOCE_EGRESADO, VINCULADO_A, OFRECE_PROYECTO.")

h2("5. Autenticacion y permisos")
p("Cuentas individuales para ESTUDIANTE, COORDINACION y ASESOR. Hashing Argon2id, "
  "sesiones revocables en BD, cookie HttpOnly same-origin, proteccion CSRF double-submit, "
  "autorizacion server-side por rol (RD-14). Clave API separada solo para sincronizacion derivada.")

h2("6. API REST")
p("CRUD por base (estudiantes, asesores, empresas, proyectos, asignaciones, expedientes, rubricas), "
  "endpoints integrados, outbox (list, run, diff, reconcile), recomendacion y ruta de contacto, "
  "health. OpenAPI exportado en docs/api/openapi.json.")

h2("7. Interfaz web")
p("Vue 3 + TypeScript + Vite. Vistas por rol: login, dashboard con tabs (Estudiantes, Proyectos, "
  "Asignaciones, Expedientes, Recomendacion, Outbox). Acciones adaptadas al rol del usuario.")

h2("8. Pruebas")
p("46 casos de base (13 relacionales, 9 documentales, 8 de grafo, 8 de coherencia, 6 unitarios, "
  "4 E2E Playwright) + catologos directo (19/19) y contra la API (10/10). "
  "Incluye concurrencia por ultimo cupo, rollback explicito, falla parcial y reconciliacion, "
  "rendimiento basico (p95 <= 236 ms).")

h2("9. Puesta en marcha")
p("1. docker compose up -d --wait\n"
  "2. python -m venv .venv && pip install -r requirements-dev.txt\n"
  "3. python scripts/bootstrap.py\n"
  "4. python scripts/seed_accounts.py\n"
  "5. python scripts/check_consistency.py\n"
  "6. uvicorn backend.app.main:app --port 8001\n"
  "7. cd frontend && npm install && npm run dev")

h2("10. Credenciales de demostracion")
p("Contrasena para todas las cuentas: RedResidencias2026!\n"
  "coordinacion@redresidencias.upch (COORDINACION)\n"
  "lucia@redresidencias.upch, mateo@redresidencias.upch, ana@redresidencias.upch (ESTUDIANTE)\n"
  "asesora@redresidencias.upch, asesor.horizonte@redresidencias.upch, asesora.andina@redresidencias.upch (ASESOR)")

h2("11. Evidencias")
p("docs/pruebas/evidencias/: f0_versiones.md, f4_bootstrap.md, f4_postgresql.md, f4_documental.md, "
  "f4_grafo.md, f4_pruebas.md, f5_catalogo.json, f7_falla_parcial.json, f7_rendimiento.json, "
  "f7_catalogo_api.json, f7_informe_final.md.")

pdf.output("docs/RedResidencias_UPCH.pdf")
print("PDF generado: docs/RedResidencias_UPCH.pdf")
