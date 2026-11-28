from playwright.sync_api import sync_playwright
import os

BASE = "http://localhost:5173"
OUT = "docs/screenshots"
os.makedirs(OUT, exist_ok=True)

def login(page, username, password):
    page.goto(BASE + "/login")
    page.wait_for_timeout(500)
    page.fill('input[placeholder="usuario"]', username)
    page.fill('input[placeholder="contraseña"]', password)
    page.click("button:has-text('Entrar')")
    page.wait_for_url(BASE + "/app", timeout=10000)
    page.wait_for_timeout(1000)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1280, "height": 800})

    def shot(name, full=False):
        page.screenshot(path=f"{OUT}/{name}", full_page=full)
        print(f"  -> {name}")

    # 1. Landing page
    page.goto(BASE)
    page.wait_for_timeout(2000)
    shot("01_landing.png", full=True)
    print("1. Landing OK")

    # 2. Login page
    page.goto(BASE + "/login")
    page.wait_for_timeout(500)
    shot("02_login.png")
    print("2. Login OK")

    # 3. Dashboard as coordinacion
    login(page, "coordinacion@redresidencias.upch", "RedResidencias2026!")
    shot("03_dashboard_coord.png")
    print("3. Dashboard (coord) OK")

    # 4. Students tab (coord)
    page.click("button:has-text('Estudiantes')")
    page.wait_for_timeout(1000)
    shot("04_students.png")
    print("4. Students OK")

    # 5. Projects tab (coord)
    page.click("button:has-text('Proyectos')")
    page.wait_for_timeout(1000)
    shot("05_projects.png")
    print("5. Projects OK")

    # 6. Assignments tab (coord)
    page.click("button:has-text('Asignaciones')")
    page.wait_for_timeout(1000)
    shot("06_assignments.png")
    print("6. Assignments OK")

    # 7. Outbox tab (coord)
    page.click("button:has-text('Outbox')")
    page.wait_for_timeout(500)
    try:
        page.click("button:has-text('Calcular diff')")
        page.wait_for_timeout(1000)
    except Exception:
        pass
    shot("07_outbox.png")
    print("7. Outbox OK")

    # 8. Login as student (mateo)
    login(page, "mateo@redresidencias.upch", "RedResidencias2026!")
    shot("08_dashboard_student.png")
    print("8. Dashboard (student) OK")

    # 9. Recommendations tab (student)
    page.click("button:has-text('Recomendación')")
    page.wait_for_timeout(500)
    try:
        page.click("button:has-text('Recomendar')")
        page.wait_for_timeout(1000)
    except Exception:
        pass
    shot("09_recommendations.png")
    print("9. Recommendations OK")

    # 10. Expedientes tab (student)
    page.click("button:has-text('Expedientes')")
    page.wait_for_timeout(500)
    try:
        page.click("button:has-text('Cargar')")
        page.wait_for_timeout(1000)
    except Exception:
        pass
    shot("10_expedientes.png")
    print("10. Expedientes OK")

    # 11. Profile (student)
    try:
        page.click("button:has-text('Mi perfil')")
        page.wait_for_timeout(2000)
    except Exception:
        pass
    shot("11_profile.png", full=True)
    print("11. Profile OK")

    # 12. Login as asesor
    login(page, "asesora@redresidencias.upch", "RedResidencias2026!")
    shot("12_dashboard_asesor.png")
    print("12. Dashboard (asesor) OK")

    # 13. Expedientes tab (asesor)
    page.click("button:has-text('Expedientes')")
    page.wait_for_timeout(500)
    try:
        page.click("button:has-text('Cargar')")
        page.wait_for_timeout(1000)
    except Exception:
        pass
    shot("13_expedientes_asesor.png")
    print("13. Expedientes (asesor) OK")

    browser.close()
    print("All screenshots taken!")
