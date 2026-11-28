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

h2("A) Reglas de dominio y errores")

h2("1. Reglas RD-01 a RD-14 (una frase por regla)")
bullet("RD-01: Cada entidad tiene UUID global unico e inmutable; las tablas tipadas referencian identidad(id,tipo) para evitar cruce de subtipos.")
bullet("RD-02: PostgreSQL posee identidades/estados, Mongo posee expedientes/rubricas, Neo4j posee relaciones. No hay espejos completos.")
bullet("RD-03: Nueva asignacion requiere estudiante ACTIVO y proyecto ABIERTO.")
bullet("RD-04: Un estudiante puede tener a lo sumo una asignacion ACTIVA.")
bullet("RD-05: El cupo cuenta solo asignaciones ACTIVA; con dos solicitudes por la ultima plaza, exactamente una se confirma.")
bullet("RD-06: La asignacion requiere asesor ACADEMICO; asesor EMPRESARIAL opcional de la misma empresa.")
bullet("RD-07: Toda referencia debe resolver identidad valida; no se borra en cascada una entidad con dependencias.")
bullet("RD-08: A lo sumo un expediente Mongo por asignacion; periodo YYYY-MM unico dentro del expediente.")
bullet("RD-09: La rubrica (empresa, carrera, version) es compuesta e inmutable.")
bullet("RD-10: Neo4j usa entidad comun con etiquetas aditivas; cuatro aristas propias con direccion y par unico.")
bullet("RD-11: Recomendacion ordena por interseccion de competencias; ruta recorre solo CONOCE_EGRESADO y VINCULADO_A.")
bullet("RD-12: Ausente confirmado solo tras consultar con exito; no disponible cuando no se pudo consultar.")
bullet("RD-13: Solo cuentas de rol cerrado (ESTUDIANTE, COORDINACION, ASESOR); sesiones revocables con token opaco.")
bullet("RD-14: Denegacion por defecto; el servidor valida en cada solicitud cuenta, rol, accion, objeto y ownership.")

h2("2. Errores RR001-RR004")
bullet("RR001: Cupo agotado para el proyecto. (Este es el que sale cuando se agota el cupo.)")
bullet("RR002: El estudiante ya tiene una asignacion ACTIVA.")
bullet("RR003: Proyecto inexistente o cerrado a nuevas asignaciones.")
bullet("RR004: Estudiante o asesor invalido (inexistente, inactivo, rol incorrecto, empresa incorrecta).")

h2("B) El ejemplo de recomendacion y ruta de contacto")

h2("3. Mateo y los numeros 2 y 1")
p("Mateo Silva (estudiante 0202, ACTIVO, carrera Ambiental) tiene competencias SIG y Muestreo. "
  "Monitoreo (proyecto 0502) y Cartografia (proyecto 0503) son proyectos de residencia. "
  "El numero 2 significa que Monitoreo requiere SIG y Muestreo (ambas coinciden con Mateo). "
  "El 1 significa que Cartografia requiere SIG y Teledeteccion (solo SIG coincide). "
  "Por eso Monitoreo se recomienda antes que Cartografia.")

h2("4. Ana, Empresa Andina y los 2 saltos")
p("Ana Torres (estudiante 0203, EGRESADA) es quien conoce a Mateo. "
  "Empresa Andina (0402) es la empresa receptora del proyecto Monitoreo. "
  "'2 saltos' significa que para ir de Mateo a Empresa Andina hay que pasar por 2 relaciones: "
  "Mateo -> Ana (CONOCE_EGRESADO) -> Empresa Andina (VINCULADO_A). No hay arista directa Mateo->Andina.")

h2("5. Redaccion en 2 frases")
p("Mateo comparte dos competencias con el proyecto Monitoreo de cuencas y solo una con Cartografia, "
  "por lo que Monitoreo se recomienda primero. Para contactar a Empresa Andina, Mateo puede pasar "
  "por Ana, una egresada vinculada a esa empresa, en dos pasos.")

h2("C) Pruebas y datos")

h2("6. Las 56 pruebas")
bullet("38 de base (database/): 13 relacionales + 9 documentales + 8 de grafo + 8 de coherencia.")
bullet("8 de integracion API (tests/integration/test_api.py): contra la API real.")
bullet("6 unitarias (tests/unit/test_unit.py): auth y diff con repositorios simulados.")
bullet("4 E2E (tests/e2e/test_ui.py): login, tabs, crear estudiante, recomendacion.")
bullet("Total: 56. Todas pasan.")

h2("7. Prueba de concurrencia")
p("Se enviaron 2 solicitudes simultaneas por el ultimo cupo de un proyecto con cupo 1. "
  "Resultado exacto: 1 exito (asignacion creada) y 1 rechazo con SQLSTATE RR001 (cupo agotado). "
  "Solo queda 1 fila ACTIVA en la base.")

h2("8. Falla parcial")
p("Se detuvo Neo4j. Se creo un proyecto en PostgreSQL (el evento outbox quedo pendiente porque Neo4j "
  "no estaba disponible). El diff reporto la arista OFRECE_PROYECTO faltante en Neo4j. Al reiniciar "
  "Neo4j, reconcile creo el nodo y la arista faltante. El diff final quedo limpio (ok: true).")

h2("9. Latencia p95")
p("p95 <= 236 ms en recomendacion (Neo4j), p95 <= 189 ms en diff (3 motores). "
  "Medicion: 20 repeticiones por endpoint. Entorno: Windows 11, Docker Desktop, motores en localhost "
  "(127.0.0.1), API en 127.0.0.1:8001.")

h2("10. Catalogo 19/19 y 10/10")
p("El catalogo es un conjunto de operaciones ejecutables contra las bases. Los 19 son operaciones directas "
  "(CRUD, consultas, validaciones, coherencia). Los 10 son las mismas operaciones ejecutadas a traves de "
  "la API REST. Ambos dan 100% OK.")

h2("11. Bootstrap: 19 identidades, 12 nodos, 17 relaciones")
p("Las 19 identidades son los UUIDs sembrados en PostgreSQL (2 carreras, 3 estudiantes, 3 asesores, "
  "2 empresas, 3 proyectos, 4 competencias, 2 asignaciones). Los 12 nodos son las entidades en Neo4j "
  "(3 estudiantes + 2 empresas + 3 proyectos + 4 competencias). Las 17 relaciones son las aristas del "
  "grafo (6 TIENE_COMPETENCIA + 6 REQUIERE_COMPETENCIA + 1 CONOCE_EGRESADO + 1 VINCULADO_A + "
  "3 OFRECE_PROYECTO). 'Identico' significa que ejecutar bootstrap 2 veces sin --reset produce "
  "exactamente los mismos conteos (no se duplican datos).")

h2("D) Interpretacion y alcance")

h2("12. Significado en la practica")
bullet("Coordinacion: controla cupos de proyectos concurrentemente, administra catalogos, supervisa asignaciones y reconcilia divergencias entre bases.")
bullet("Asesores: evaluan expedientes solo de sus asignados, con rubricas versionadas.")
bullet("Estudiantes: consultan su asignacion, expediente, recomendacion de proyectos por competencias y ruta de contacto con empresas.")

h2("13. Alcance")
p("3 roles (ESTUDIANTE, COORDINACION, ASESOR), 7 fases (F0-F7), datos sinteticos (sin identificadores "
  "personales reales), entorno local en Docker (Windows, puertos 55433/57018/57688/8001/5173). "
  "No desplegado en servidor.")

h2("14. Limitaciones")
bullet("Backend sincronico: los endpoints de FastAPI usan drivers sincronicos (bloquean el hilo durante la consulta). Funciona pero no escala a miles de usuarios simultaneos.")
bullet("Sin paginacion: los listados devuelven todos los registros sin paginas. Con muchos datos, la respuesta seria lenta.")
bullet("CI/CD solo configurado: existe el archivo .github/workflows/ci.yml pero no se ha ejecutado en GitHub Actions.")
bullet("Cookies Secure solo en produccion: en desarrollo las cookies no son Secure (HTTP); en produccion se activan con COOKIE_SECURE=true (HTTPS).")

h2("E) Terminos tecnicos")

h2("15. Definiciones de una linea")
bullet("Outbox transaccional: patron donde un evento se escribe en la misma transaccion que el cambio de datos, para proyectarlo despues a sistemas derivados de forma confiable.")
bullet("Diff: comparacion entre la fuente de verdad (PostgreSQL) y las bases derivadas (MongoDB, Neo4j) para detectar divergencias.")
bullet("Reconcile: proceso que repara las divergencias detectadas por diff (crea nodos/aristas faltantes, elimina huerfanos).")
bullet("Bootstrap idempotente: script que aplica esquemas y semilla sin duplicar datos al ejecutarse varias veces.")
bullet("Identidad tipada: cada entidad tiene un UUID global y un tipo fijo; las tablas referencian identidad(id,tipo) para evitar cruce de subtipos.")
bullet("Rubricas versionadas: catalogo de criterios de evaluacion por empresa y carrera, con versiones inmutables; cada evaluacion referencia una version específica.")

# Add screenshots
screenshots = [
    ("docs/screenshots/01_landing.png", "Landing page con fondo 3D y scrollytelling"),
    ("docs/screenshots/02_login.png", "Pantalla de login"),
    ("docs/screenshots/03_dashboard_coord.png", "Dashboard - coordinacion"),
    ("docs/screenshots/04_students.png", "Tab Estudiantes con paginacion"),
    ("docs/screenshots/05_projects.png", "Tab Proyectos con cupo disponible"),
    ("docs/screenshots/06_assignments.png", "Tab Asignaciones"),
    ("docs/screenshots/07_outbox.png", "Tab Outbox (diff)"),
    ("docs/screenshots/08_dashboard_student.png", "Dashboard - estudiante (Mateo)"),
    ("docs/screenshots/09_recommendations.png", "Recomendacion por competencias"),
    ("docs/screenshots/10_expedientes.png", "Expedientes"),
    ("docs/screenshots/11_profile.png", "Mi perfil (I-01)"),
    ("docs/screenshots/12_dashboard_asesor.png", "Dashboard - asesor"),
    ("docs/screenshots/13_expedientes_asesor.png", "Expedientes (asesor)"),
]

for path, caption in screenshots:
    if os.path.exists(path):
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, caption, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(2)
        pdf.image(path, x=10, w=190)
        pdf.ln(5)

pdf.output("docs/respuestas_15_preguntas.pdf")
print("PDF generado: docs/respuestas_15_preguntas.pdf")
