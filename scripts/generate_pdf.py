"""Generate the Spanish project overview (optional dependency: reportlab)."""

from __future__ import annotations

import argparse
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parents[1]
NAVY = colors.HexColor("#12304A")
INK = colors.HexColor("#213548")
MUTED = colors.HexColor("#43596B")
TEAL = colors.HexColor("#006D67")
PALE = colors.HexColor("#EDF6F5")
RULE = colors.HexColor("#D6E3EB")
MARGIN = 47
WIDTH = A4[0] - 2 * MARGIN

STYLES = {
    "label": ParagraphStyle("label", fontName="Helvetica-Bold", fontSize=10, leading=13, textColor=TEAL, spaceAfter=7),
    "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=32, leading=35, textColor=NAVY, spaceAfter=11),
    "deck": ParagraphStyle("deck", fontSize=13, leading=18, textColor=MUTED, spaceAfter=14),
    "heading": ParagraphStyle("heading", fontName="Helvetica-Bold", fontSize=15, leading=19, textColor=NAVY, spaceBefore=13, spaceAfter=6, keepWithNext=True),
    "body": ParagraphStyle("body", fontSize=10.5, leading=14.8, textColor=INK, spaceAfter=8),
    "cell": ParagraphStyle("cell", fontSize=10, leading=14, textColor=INK),
    "header": ParagraphStyle("header", fontName="Helvetica-Bold", fontSize=10, leading=13, textColor=colors.white),
    "small": ParagraphStyle("small", fontSize=9.2, leading=13, textColor=MUTED, spaceAfter=5),
    "code": ParagraphStyle("code", fontName="Courier", fontSize=9.3, leading=13.5, textColor=NAVY, spaceAfter=2),
}


def p(text: str, style: str = "body") -> Paragraph:
    return Paragraph(escape(text), STYLES[style])


def grid(headers: tuple[str, ...], rows: list[tuple[str, ...]], widths: tuple[float, ...]) -> Table:
    data = [[p(h, "header") for h in headers]]
    data.extend([p(cell, "cell") for cell in row] for row in rows)
    table = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [PALE, colors.white]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LINEBELOW", (0, -1), (-1, -1), 0.6, RULE),
    ]))
    return table


def footer(canvas, document) -> None:
    canvas.saveState()
    canvas.setTitle("RedResidencias UPCh | Resumen de entrega")
    canvas.setAuthor("Proyecto RedResidencias UPCh")
    canvas.setStrokeColor(RULE)
    canvas.line(MARGIN, 43, A4[0] - MARGIN, 43)
    canvas.setFillColor(MUTED)
    canvas.setFont("Helvetica", 9)
    canvas.drawString(MARGIN, 28, "RedResidencias UPCh  /  Proyecto integrador de bases de datos")
    canvas.drawRightString(A4[0] - MARGIN, 28, str(document.page))
    canvas.restoreState()


def generate(output: Path) -> None:
    page1 = [
        p("GUÍA PARA REVISAR LA ENTREGA", "label"),
        p("RedResidencias UPCh", "title"),
        p("Una aplicación para gestionar residencias profesionales y servicio social con tres motores de datos.", "deck"),
        p("Propósito y alcance", "heading"),
        p("Coordinación administra estudiantes, proyectos y asignaciones. Estudiantes consultan sus datos, expedientes y recomendaciones. Los asesores trabajan con las asignaciones que les corresponden."),
        p("Responsabilidades por motor", "heading"),
        grid(("Motor", "Datos oficiales y uso"), [
            ("PostgreSQL", "Identidades, cupos, estados y asignaciones. Confirma la escritura primaria y su evento outbox en una misma transacción."),
            ("MongoDB", "Expedientes, reportes, evaluaciones y versiones de rúbrica. Conserva contenido nativo."),
            ("Neo4j", "Relaciones de competencias y contacto. La arista OFRECE_PROYECTO se deriva del dato relacional."),
        ], (112, WIDTH - 112)),
        p("Integración y consistencia", "heading"),
        p("La recomendación combina coincidencias de Neo4j con elegibilidad y disponibilidad del catálogo relacional. La interfaz recibe un resultado único por API; no accede a los motores."),
        p("La API indica si una proyección quedó pendiente. Coordinación puede despachar y reconciliar; la reparación no elimina los expedientes nativos de MongoDB."),
        p("Documentos de referencia", "heading"),
        grid(("Contenido", "Ubicación"), [
            ("Propuesta y modelado", "docs/propuesta.md y docs/modelos/"),
            ("Arquitectura y tecnologías", "docs/arquitectura.md y docs/decisiones-tecnologicas.md"),
            ("Catálogo y contrato HTTP", "docs/catalogo-operaciones.md y docs/api/openapi.json"),
            ("Pruebas e instalación", "docs/pruebas/evidencias/f7_informe_final.md y README.md"),
        ], (164, WIDTH - 164)),
    ]

    page2 = [
        p("PUESTA EN MARCHA Y EVIDENCIA", "label"),
        p("Reproducir la revisión", "title"),
        p("Use un entorno local aislado y siga el README para instalar dependencias y configurar los puertos.", "deck"),
        p("Arranque local", "heading"),
        p("Cree .env a partir de .env.example con valores de prueba. No incluya credenciales reales en la entrega."),
        p("docker compose --env-file .env up -d --wait", "code"),
        p("python scripts/bootstrap.py", "code"),
        p("python scripts/seed_accounts.py", "code"),
        p("python -m uvicorn backend.main:app --host 127.0.0.1 --port 8001", "code"),
        p("Desde frontend/, instale las dependencias descritas en el README y luego ejecute npm run dev en otra terminal."),
        p("Resultados verificados", "heading"),
        grid(("Verificación", "Resultado"), [
            ("Bases, unidades e integración", "124 pruebas Python aprobadas con el perfil integrado."),
            ("Catálogo directo", "19/19 en la versión final; OP-INT-01 devolvió código cero y OP-REL-07 confirmó RR002."),
            ("Interfaz y catálogo API", "12 E2E Chromium, 7 pruebas del cliente y 10/10 comprobaciones de API."),
            ("Falla parcial", "En la auditoría previa se informó la proyección pendiente, se detectó la arista faltante y se confirmó su recuperación."),
            ("Rendimiento básico", "Versión final: 100 solicitudes secuenciales en cinco endpoints; no es una prueba de carga."),
        ], (218, WIDTH - 218)),
        Spacer(1, 5),
        p("Evidencia de un entorno local aislado sobre f68b5d2 con los parches aplicados. El informe F7 distingue las ejecuciones nuevas de las capturas históricas.", "small"),
        p("Perfil integrado I-01", "heading"),
        p("Mi perfil reúne la ficha y la asignación, el expediente, las recomendaciones y los compañeros afines. Cada fuente muestra su propio estado. La excepción de RD-14 solo expone el nombre y las competencias compartidas de compañeros activos, no sus registros ni identificadores."),
    ]

    output.parent.mkdir(parents=True, exist_ok=True)
    document = SimpleDocTemplate(
        str(output), pagesize=A4, leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=52, bottomMargin=65, invariant=1,
    )
    document.build([*page1, PageBreak(), *page2], onFirstPage=footer, onLaterPages=footer)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "docs" / "RedResidencias_UPCH.pdf")
    args = parser.parse_args()
    generate(args.output)


if __name__ == "__main__":
    main()
