from __future__ import annotations

import os
import uuid

import pytest
from playwright.sync_api import Page, expect

BASE = os.getenv("REDRESIDENCIAS_UI_URL", "http://localhost:5173").rstrip("/")


def login_page(browser, username: str):
    ctx = browser.new_context()
    p = ctx.new_page()
    p.goto(BASE + "/login")
    p.fill('input[placeholder="usuario"]', username)
    p.fill('input[placeholder="contraseña"]', os.getenv("SEED_PASSWORD", "RedResidencias2026!"))
    p.click("button:has-text('Entrar')")
    p.wait_for_url(BASE + "/app")
    try:
        yield p
    finally:
        ctx.close()


@pytest.fixture
def logged_page(browser):
    yield from login_page(browser, "coordinacion@redresidencias.upch")


@pytest.fixture
def recommendations_page(browser):
    yield from login_page(browser, "mateo@redresidencias.upch")


@pytest.fixture
def expediente_page(browser):
    yield from login_page(browser, "lucia@redresidencias.upch")


def test_login_and_dashboard(logged_page: Page):
    expect(logged_page.locator("header")).to_contain_text("RedResidencias UPCH")
    expect(logged_page.locator("header")).to_contain_text("COORDINACION")


def test_students_tab_loads(logged_page: Page):
    logged_page.click("button:has-text('Estudiantes')")
    expect(logged_page.locator("table")).to_be_visible()
    expect(logged_page.locator("th:has-text('Matrícula')")).to_be_visible()


def test_create_and_delete_student_via_ui(logged_page: Page):
    logged_page.click("button:has-text('Estudiantes')")
    mat = f"UI{uuid.uuid4().hex[:8]}"
    logged_page.fill('input[placeholder="matrícula"]', mat)
    logged_page.fill('input[placeholder="nombre"]', "Alumno UI")
    logged_page.click("button:has-text('Crear')")
    row = logged_page.get_by_role("row").filter(has_text=mat)
    expect(row).to_be_visible()
    logged_page.once("dialog", lambda dialog: dialog.accept())
    row.get_by_role("button", name="Eliminar").click()
    expect(row).to_have_count(0)


def test_recommendations_tab(recommendations_page: Page):
    recommendations_page.get_by_role("button", name="Recomendación").click()
    recommendations_page.get_by_role("button", name="Recomendar").click()
    expect(recommendations_page.get_by_role("cell", name="Monitoreo de cuencas")).to_be_visible()


def test_recommendations_does_not_report_an_unavailable_graph_as_empty(recommendations_page: Page):
    recommendations_page.route("**/api/graph/recommendations/*", lambda route: route.fulfill(status=503, json={"detail": "unavailable"}))
    recommendations_page.get_by_role("button", name="Recomendación").click()
    recommendations_page.get_by_role("button", name="Recomendar").click()
    expect(recommendations_page.get_by_role("alert")).to_contain_text("no están disponibles")
    expect(recommendations_page.get_by_text("No hay proyectos coincidentes.")).to_have_count(0)


def test_projects_tab_loads(logged_page: Page):
    logged_page.click("button:has-text('Proyectos')")
    expect(logged_page.locator("table")).to_be_visible()
    expect(logged_page.locator("th:has-text('Nombre')")).to_be_visible()


def test_assignments_tab_loads(logged_page: Page):
    logged_page.click("button:has-text('Asignaciones')")
    expect(logged_page.locator("table")).to_be_visible()


def test_expedientes_tab_loads(expediente_page: Page):
    expediente_page.get_by_role("button", name="Expedientes").click()
    expediente_page.get_by_role("button", name="Cargar").click()
    expect(expediente_page.get_by_role("heading", name="Reportes")).to_be_visible()
    expect(expediente_page.get_by_role("button", name="Agregar")).to_have_count(0)


def test_i01_profile_shows_own_assignment_and_affine_peer(expediente_page: Page):
    expediente_page.get_by_role("button", name="Mi perfil", exact=True).click()
    expect(expediente_page.get_by_text("Seguimiento de manantiales", exact=False).first).to_be_visible()
    expect(expediente_page.get_by_text("Monitoreo de cuencas", exact=False).first).to_be_visible()
    expect(expediente_page.get_by_text("Mateo Silva", exact=False).first).to_be_visible()
    expect(expediente_page.get_by_text("10000000-0000-4000-8000-000000000202", exact=False)).to_have_count(0)


def test_i01_profile_preserves_academic_data_and_retries_an_unavailable_graph(expediente_page: Page):
    def mark_graph_unavailable(route):
        response = route.fetch()
        profile = response.json()
        profile["operation_status"] = "partial"
        profile["neo4j"] = {"status": "unavailable", "data": {"recommendations": [], "peers": []}}
        route.fulfill(response=response, json=profile)

    expediente_page.route("**/api/profile/me", mark_graph_unavailable, times=1)
    expediente_page.get_by_role("button", name="Mi perfil", exact=True).click()
    expect(expediente_page.get_by_text("Seguimiento de manantiales", exact=False).first).to_be_visible()
    expect(expediente_page.get_by_text("No disponible en este momento", exact=True)).to_be_visible()
    expect(expediente_page.get_by_text("No hay compañeros para mostrar.")).to_have_count(0)
    expediente_page.get_by_role("button", name="Actualizar perfil", exact=True).click()
    expect(expediente_page.get_by_text("Mateo Silva", exact=False).first).to_be_visible()


def test_outbox_tab_loads(logged_page: Page):
    logged_page.click("button:has-text('Outbox')")
    logged_page.click("button:has-text('Calcular diff')")
    expect(logged_page.locator("pre")).to_contain_text('"neo4j_available": true')


def test_logout(logged_page: Page):
    logged_page.click("button:has-text('Salir')")
    logged_page.wait_for_url(BASE + "/login")
    expect(logged_page.locator("h1")).to_contain_text("RedResidencias")
