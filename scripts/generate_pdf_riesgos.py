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

title("Actividad Unidad IV - Riesgos de Proyecto de Software")
p("Proyecto: RedResidencias UPCH")
p("Materia: Formulacion de Proyectos de Tecnologia")
p("Alumno: Luis Emilio Jaras Sanchez")
p("Fecha: 26 de noviembre de 2026")

h2("Respuestas a las preguntas del proyecto")

p("1. Nombre y problema: RedResidencias UPCH. Resuelve la gestion de residencias profesionales y servicio social: asignaciones sin control de cupo concurrente, expedientes dispersos, sin trazabilidad entre bases de datos heterogeneas.")
p("2. Usuarios/beneficiarios: Estudiantes, asesores (academicos y empresariales) y coordinacion de la universidad.")
p("3. Tecnologias: Python 3.13, FastAPI, Vue 3 + TypeScript + Vite, PostgreSQL 16, MongoDB 8, Neo4j 2026 Community, Docker Compose, Three.js, GSAP.")
p("4. Servicios externos de terceros: Ninguno de pago en produccion. Docker (local), GitHub (repositorio). No hay pasarelas de pago, correo ni mapas. OpenCode AI para generacion de imagenes (fallo por saldo).")
p("5. Terminados: F0-F7 (bases, API, UI, pruebas, documentacion, catalogos, falla parcial, rendimiento). Faltan: despliegue en servidor, CI/CD ejecutado, paginacion en UI, validacion avanzada en UI, tests E2E de flujos complejos.")
p("6. Integrantes: 2 (Luis Emilio Jaras Sanchez, Antonio de Dejoyos Hernandez). Experiencia: se infiere del proyecto (Python, Vue, bases de datos, Docker).")
p("7. Presupuesto: $0 (proyecto academico, infraestructura local, sin costos monetarios directos).")
p("8. Fecha de entrega: 27 de noviembre de 2026. Queda 1 dia.")
p("9. Requisitos no definidos/cambiantes: UI basica sin validacion avanzada, sin paginacion, cookies Secure solo en produccion, CI/CD solo configurado.")
p("10. Datos personales: No. Datos sinteticos sin identificadores personales reales (RD-13). No hay disposicion legal aplicable.")
p("11. Riesgos vividos: Falla parcial de Neo4j (simulada), concurrencia por cupo (probada y resuelta), transaction abortada en PostgreSQL (resuelta con thread-local), generacion de imagenes sin saldo (fallo).")

h2("A) Riesgos especificos del proyecto")

risks = [
    ("R01", "Caida de Neo4j durante operacion", "Operativo", "Externo", "El motor Neo4j deja de responder (contenedor detenido, OOM, red).", "La API no puede consultar recomendaciones ni rutas; el diff reporta divergencia.", "2 (media) - se simulo exitosamente en F7, demuestra que puede ocurrir.", "3 (alto) - bloquea funcionalidades de grafo para todos los usuarios."),
    ("R02", "Concurrencia por el ultimo cupo", "Tecnico", "Interno", "Dos solicitudes simultaneas por la ultima plaza de un proyecto.", "Sin serializacion, ambos podrian insertar y exceder el cupo.", "2 (media) - es un escenario real en periodos de inscripcion.", "3 (alto) - asignacion por encima del cupo, inconsistencia de datos."),
    ("R03", "Transaction abortada en PostgreSQL", "Tecnico", "Interno", "Un error SQL (ej. violacion de restriccion) deja la conexion en estado INERROR sin rollback.", "Todas las operaciones posteriores fallan hasta reiniciar la conexion.", "2 (media) - ocurrio durante el desarrollo (run_catalog_api).", "2 (medio) - se resolvio con thread-local + rollback, pero puede reaparecer."),
    ("R04", "Ausencia de paginacion con muchos datos", "Operativo", "Interno", "Los listados (estudiantes, proyectos) devuelven todos los registros sin limite.", "Respuestas lentas o timeouts con datasets grandes.", "2 (media) - el proyecto usa datos sinteticos pequeños, pero en produccion creceria.", "2 (medio) - degradacion de rendimiento, mala experiencia de usuario."),
    ("R05", "Backend sincronico no escala", "Tecnico", "Interno", "FastAPI usa drivers sincronicos en threadpool; no hay async/await real.", "Con muchos usuarios simultaneos, los tiempos de respuesta se degradan.", "2 (media) - el proyecto no ha sido probado con carga real.", "2 (medio) - limita el uso en produccion con muchos usuarios."),
    ("R06", "Dependencia de infraestructura local (Docker)", "Operativo", "Externo", "Los tres motores corren en Docker Desktop local; si Docker falla, todo se detiene.", "El sistema completo queda inaccesible.", "1 (baja) - Docker Desktop es estable en desarrollo.", "3 (alto) - sin motores, no hay aplicacion."),
    ("R07", "Cambio de requisitos de UI a ultimo momento", "Temporal", "Interno", "El profesor o el equipo pide cambios de interfaz cerca de la entrega.", "Retraso en la entrega o funcionalidades a medias.", "2 (media) - ya ocurrio (la UI se añadio por autorizacion posterior).", "2 (medio) - la UI es funcional pero basica; cambios grandes requeririan tiempo."),
    ("R08", "Experiencia limitada del equipo con Vue/TypeScript", "Humano", "Interno", "El equipo tiene mas experiencia en backend que en frontend.", "La UI es funcional pero sin validacion avanzada ni tests E2E de flujos complejos.", "2 (media) - la UI se construyo en F6 con tiempo limitado.", "2 (medio) - la interfaz cumple pero no es pulida."),
    ("R09", "Presupuesto cero", "Economico", "Interno", "No hay presupuesto para servicios cloud, licencias o infraestructura.", "No se puede desplegar en un servidor real ni contratar servicios de terceros.", "3 (alta) - el proyecto es academico sin financiamiento.", "1 (bajo) - el proyecto corre localmente; no afecta la funcionalidad."),
    ("R10", "Fecha de entrega inminente (1 dia)", "Temporal", "Interno", "Queda un dia para la entrega (27 de noviembre de 2026).", "No hay tiempo para mejoras significativas ni pruebas adicionales.", "3 (alta) - la fecha es fija.", "3 (alto) - cualquier fallo de ultimo momento no se puede corregir a tiempo."),
    ("R11", "Dependencia de servicios externos (OpenCode AI)", "Operativo", "Externo", "La generacion de imagenes dependia de OpenCode Models, que fallo por saldo insuficiente.", "Las imagenes del poster no se generaron automaticamente; se tuvieron que crear prompts manuales.", "2 (media) - ya ocurrio durante el desarrollo.", "1 (bajo) - el proyecto no depende de imagenes para funcionar; solo afecto el poster."),
    ("R12", "Datos sinteticos sin validacion real", "Operativo", "Interno", "Los datos de prueba son sinteticos; no se valido con usuarios reales.", "Pueden existir casos de uso no contemplados que fallen en produccion.", "2 (media) - es un proyecto academico sin usuarios reales.", "2 (medio) - los tests cubren los casos modelados, pero no casos edge reales."),
]

for r in risks:
    h3(f"{r[0]} - {r[1]}")
    p(f"Categoria: {r[2]} | Tipo: {r[3]}")
    p(f"Causa: {r[4]}")
    p(f"Consecuencia: {r[5]}")
    p(f"Probabilidad: {r[6]}")
    p(f"Impacto: {r[7]}")
    pdf.ln(2)

h2("C) Tabla de riesgos")

# Table header
pdf.set_font("Helvetica", "B", 8)
cols = ["ID", "Riesgo", "Cat.", "Causa", "Consecuencia", "P", "I", "Tipo"]
widths = [12, 38, 18, 30, 30, 8, 8, 16]
for i, c in enumerate(cols):
    pdf.cell(widths[i], 6, c, border=1)
pdf.ln()

pdf.set_font("Helvetica", "", 7)
for r in risks:
    # short versions
    short_causa = r[4][:45]
    short_cons = r[5][:45]
    vals = [r[0], r[1][:30], r[2][:12], short_causa, short_cons, r[6][0], r[7][0], r[3]]
    for i, v in enumerate(vals):
        pdf.cell(widths[i], 5, v, border=1)
    pdf.ln()

h2("D) Analisis de tres riesgos que merecen mayor atencion")

h3("1. R10 - Fecha de entrega inminente (P=3, I=3, score=9)")
p("Es el riesgo mas critico porque combina la mayor probabilidad (la fecha ya esta fija) con el mayor impacto (no hay tiempo para corregir fallos de ultimo momento). Cualquier bug descubierto hoy no se puede resolver antes de la entrega.")

h3("2. R02 - Concurrencia por el ultimo cupo (P=2, I=3, score=6)")
p("Aunque se mitigo con SELECT ... FOR UPDATE, el riesgo persiste porque el proyecto no ha sido probado con carga real de multiples usuarios simultaneos. Si la serializacion falla bajo carga, se podria exceder el cupo de un proyecto, lo que es un error de negocio grave.")

h3("3. R01 - Caida de Neo4j durante operacion (P=2, I=3, score=6)")
p("Se simulo exitosamente, pero en un escenario real la recuperacion depende de que la coordinacion ejecute reconcile manualmente. Si nadie lo ejecuta, las funcionalidades de grafo (recomendacion, rutas) quedan bloqueadas indefinidamente. Ademas, el backend no reconecta automaticamente si el driver de Neo4j queda en estado roto.")

h2("E) Analisis cuantitativo (Perdida esperada = Probabilidad x Costo)")

p("Como el proyecto es academico con presupuesto $0, se usan horas de trabajo como unidad de costo. Estimacion basada en el tamaño del proyecto (56 pruebas, 7 fases, 2 integrantes).")

# Quantitative table
pdf.set_font("Helvetica", "B", 8)
qcols = ["ID", "Riesgo", "P", "Costo (h)", "P x Costo"]
qwidths = [12, 60, 8, 20, 20]
for i, c in enumerate(qcols):
    pdf.cell(qwidths[i], 6, c, border=1)
pdf.ln()

quant = [
    ("R10", "Fecha inminente", 3, 40, 120),
    ("R05", "Backend sincronico", 2, 20, 40),
    ("R07", "Cambio requisitos UI", 2, 10, 20),
    ("R04", "Sin paginacion", 2, 6, 12),
    ("R02", "Concurrencia", 2, 8, 16),
    ("R08", "Experiencia limitada Vue", 2, 8, 16),
    ("R12", "Datos sinteticos", 2, 5, 10),
    ("R03", "Transaction abortada", 2, 3, 6),
    ("R01", "Caida Neo4j", 2, 4, 8),
    ("R11", "Dependencia OpenCode AI", 2, 2, 4),
    ("R09", "Presupuesto cero", 3, 0, 0),
]

pdf.set_font("Helvetica", "", 8)
total = 0
for q in quant:
    vals = [q[0], q[1], str(q[2]), str(q[3]), str(q[4])]
    for i, v in enumerate(vals):
        pdf.cell(qwidths[i], 5, v, border=1)
    pdf.ln()
    total += q[4]

pdf.set_font("Helvetica", "B", 8)
pdf.cell(qwidths[0]+qwidths[1]+qwidths[2]+qwidths[3], 5, "Total", border=1)
pdf.cell(qwidths[4], 5, str(total) + " h", border=1)
pdf.ln()

p("")
p("Los 3 riesgos con mayor perdida esperada:")
bullet("R10 (fecha inminente): 120 h")
bullet("R05 (backend sincronico): 40 h")
bullet("R07 (cambio requisitos UI): 20 h")

p("Nota: Estos costos son estimaciones basadas en el tamaño del proyecto. Si el profesor pide datos reales de tu equipo (horas invertidas, costos de infraestructura), ajusta los valores de la columna 'Costo estimado'.")

pdf.output("docs/riesgos_proyecto_software.pdf")
print("PDF generado: docs/riesgos_proyecto_software.pdf")
print("Tamaño:", os.path.getsize("docs/riesgos_proyecto_software.pdf"), "bytes")
