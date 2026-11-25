from __future__ import annotations

import uuid

import pytest
from playwright.sync_api import Page, expect


BASE = "http://localhost:5173"


@pytest.fixture
def page(browser):
    ctx = browser.new_context()
    p = ctx.new_page()
    yield p
    ctx.close()


def test_login_and_dashboard(page: Page):
    page.goto(BASE + "/login")
    page.fill('input[placeholder="usuario"]', "coordinacion@redresidencias.upch")
    page.fill('input[placeholder="contraseña"]', "RedResidencias2026!")
    page.click("button:has-text('Entrar')")
    page.wait_for_url(BASE + "/app")
    expect(page.locator("header")).to_contain_text("RedResidencias UPCH")
    expect(page.locator("header")).to_contain_text("COORDINACION")


def test_students_tab_loads(page: Page):
    page.goto(BASE + "/login")
    page.fill('input[placeholder="usuario"]', "coordinacion@redresidencias.upch")
    page.fill('input[placeholder="contraseña"]', "RedResidencias2026!")
    page.click("button:has-text('Entrar')")
    page.wait_for_url(BASE + "/app")
    page.click("button:has-text('Estudiantes')")
    expect(page.locator("table")).to_be_visible()
    expect(page.locator("th:has-text('Matrícula')")).to_be_visible()


def test_create_and_delete_student_via_ui(page: Page):
    page.goto(BASE + "/login")
    page.fill('input[placeholder="usuario"]', "coordinacion@redresidencias.upch")
    page.fill('input[placeholder="contraseña"]', "RedResidencias2026!")
    page.click("button:has-text('Entrar')")
    page.wait_for_url(BASE + "/app")
    page.click("button:has-text('Estudiantes')")
    mat = f"UI{uuid.uuid4().hex[:8]}"
    page.fill('input[placeholder="matrícula"]', mat)
    page.fill('input[placeholder="nombre"]', "Alumno UI")
    page.click("button:has-text('Crear')")
    page.wait_for_timeout(1000)
    expect(page.locator(f"td:has-text('{mat}')")).to_be_visible()
    # cleanup via API is handled by backend tests; UI has no delete button for students,
    # so leave it (will be cleaned by bootstrap --reset if needed).


def test_recommendations_tab(page: Page):
    page.goto(BASE + "/login")
    page.fill('input[placeholder="usuario"]', "coordinacion@redresidencias.upch")
    page.fill('input[placeholder="contraseña"]', "RedResidencias2026!")
    page.click("button:has-text('Entrar')")
    page.wait_for_url(BASE + "/app")
    page.click("button:has-text('Recomendación')")
    page.click("button:has-text('Recomendar')")
    page.wait_for_timeout(1000)
    expect(page.locator("table")).to_be_visible()
