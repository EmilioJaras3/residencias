from __future__ import annotations

import uuid

import pytest
from playwright.sync_api import Page, expect

BASE = "http://localhost:5173"


@pytest.fixture
def logged_page(browser):
    ctx = browser.new_context()
    p = ctx.new_page()
    p.goto(BASE + "/login")
    p.fill('input[placeholder="usuario"]', "coordinacion@redresidencias.upch")
    p.fill('input[placeholder="contraseña"]', "RedResidencias2026!")
    p.click("button:has-text('Entrar')")
    p.wait_for_url(BASE + "/app")
    yield p
    ctx.close()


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
    logged_page.wait_for_timeout(1000)
    expect(logged_page.locator(f"td:has-text('{mat}')")).to_be_visible()


def test_recommendations_tab(logged_page: Page):
    logged_page.click("button:has-text('Recomendación')")
    logged_page.click("button:has-text('Recomendar')")
    logged_page.wait_for_timeout(1000)
    expect(logged_page.locator("table")).to_be_visible()


def test_projects_tab_loads(logged_page: Page):
    logged_page.click("button:has-text('Proyectos')")
    expect(logged_page.locator("table")).to_be_visible()
    expect(logged_page.locator("th:has-text('Nombre')")).to_be_visible()


def test_assignments_tab_loads(logged_page: Page):
    logged_page.click("button:has-text('Asignaciones')")
    expect(logged_page.locator("table")).to_be_visible()


def test_expedientes_tab_loads(logged_page: Page):
    logged_page.click("button:has-text('Expedientes')")
    logged_page.click("button:has-text('Cargar')")
    logged_page.wait_for_timeout(1000)
    expect(logged_page.locator("h3:has-text('Reportes')")).to_be_visible()


def test_outbox_tab_loads(logged_page: Page):
    logged_page.click("button:has-text('Outbox')")
    logged_page.click("button:has-text('Calcular diff')")
    logged_page.wait_for_timeout(1000)
    expect(logged_page.locator("pre")).to_be_visible()


def test_logout(logged_page: Page):
    logged_page.click("button:has-text('Salir')")
    logged_page.wait_for_url("http://localhost:5173/login")
    expect(logged_page.locator("h1")).to_contain_text("RedResidencias")
