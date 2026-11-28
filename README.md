# RedResidencias UPCH

Aplicación web para gestionar residencias profesionales y servicio social. Una sola aplicación conectada por API a tres repositorios especializados: PostgreSQL (fuente de verdad), MongoDB (expedientes y rúbricas) y Neo4j (competencias y contactos).

## Requisitos

- Docker Desktop con las imágenes ya disponibles (PostgreSQL 16, MongoDB 8, Neo4j 2026.10).
- Python 3.13 y Node 24 (o superiores compatibles).
- Un archivo `.env` basado en `.env.example` con contraseñas locales y `SEED_PASSWORD`.

## Puesta en marcha

```powershell
# 1. Entorno
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
# Edite .env y reemplace los marcadores por contraseñas locales.

# 2. Motores
docker compose --env-file .env up -d --wait

# 3. Python
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt

# 4. Bases y cuentas
.\.venv\Scripts\python.exe scripts\bootstrap.py
.\.venv\Scripts\python.exe scripts\seed_accounts.py
.\.venv\Scripts\python.exe scripts\check_consistency.py

# 5. Backend (terminal 1)
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8001

# 6. Frontend (terminal 2)
cd frontend
npm install
npm run dev
```

La interfaz queda en `http://127.0.0.1:5173` y la API en `http://127.0.0.1:8001`. Si se usa otro puerto, indique el mismo valor en `--port`, en `API_PORT` de `.env` y en la variable `API_PORT` del proceso que inicia Vite. La documentación OpenAPI está en `/docs` y exportada en `docs/api/openapi.json`.

## Credenciales de demostración (solo desarrollo)

Las cuentas usan `SEED_PASSWORD` de `.env`; ese valor debe quedar fuera de los registros y del control de versiones.

| Usuario | Rol |
|---|---|
| coordinacion@redresidencias.upch | COORDINACION |
| lucia@redresidencias.upch | ESTUDIANTE |
| mateo@redresidencias.upch | ESTUDIANTE |
| ana@redresidencias.upch | ESTUDIANTE |
| asesora@redresidencias.upch | ASESOR |
| asesor.horizonte@redresidencias.upch | ASESOR |
| asesora.andina@redresidencias.upch | ASESOR |

## Verificación

Después de `docker compose --env-file .env up -d --wait`, inicialice los motores y las cuentas antes de las pruebas de integración:

```powershell
.\.venv\Scripts\python.exe scripts\bootstrap.py
.\.venv\Scripts\python.exe scripts\seed_accounts.py
.\.venv\Scripts\python.exe -m pytest tests\unit -q
.\.venv\Scripts\python.exe -m pytest database tests\integration -q
node --test frontend/tests/api.test.mjs
```

Las pruebas unitarias, de integración con motores y del cliente HTTP se ejecutan por separado. No se publica un conteo esperado: se registran únicamente resultados observados en la ejecución actual.

Los escenarios E2E usan Playwright y no forman parte de la suite predeterminada. Con motores, backend, frontend y cuentas ya preparados, ejecute:

```powershell
.\.venv\Scripts\python.exe -m pytest tests\e2e --browser chromium -q
```

Para usar otro puerto de interfaz, establezca `REDRESIDENCIAS_UI_URL` antes de pytest. Los catálogos y la prueba de falla parcial deben apuntar a un entorno descartable, no a motores compartidos. Configure un `COMPOSE_PROJECT_NAME` único y puertos locales distintos en `.env`.

El catálogo API verifica salud y contenido, no solo el código HTTP. El medidor registra muestras, revisión y entorno no sensible. Por defecto toma 100 muestras secuenciales por endpoint y deja 600 ms entre solicitudes para respetar el límite local. Los resultados históricos no se consideran reproducidos hasta volver a medir.

Para ensayar una caída, el nombre de Compose debe empezar por `redresidencias-audit-` y `API_PORT` debe ser distinto de `8001`. Con las cuentas de prueba preparadas, `python scripts/simulate_partial_failure.py --output evidencia-nueva.json` verifica indisponibilidad, arista faltante y recuperación sin sobrescribir el informe histórico.

## Estructura

- `database/`: DDL, semilla, validadores, restricciones, consultas y pruebas por motor.
- `backend/`: API FastAPI por capas (repos, services, controllers), autenticación, outbox, diff/run/reconcile.
- `frontend/`: UI Vue 3 + TypeScript + Vite.
- `scripts/`: bootstrap, verificación cruzada, catálogos, simulación de falla parcial, rendimiento, exportación OpenAPI.
- `docs/`: modelos, arquitectura, decisiones, estado, walkthrough e informes de evidencia.

## Puertos

- PostgreSQL `55433`, MongoDB `57018`, Neo4j `57688`, API `8001`, frontend `5173`.

## Más información

- Resumen de entrega: [RedResidencias UPCh](docs/RedResidencias_UPCH.pdf).
- Contratos y casos de prueba de las operaciones: [catálogo de operaciones](docs/catalogo-operaciones.md).
- Estado por fase: [docs/estado.md](docs/estado.md)
- Recorrido de implementación: [walkthrough.md](walkthrough.md)
- Plan de F4: [implementation_plan.md](implementation_plan.md)
- Evidencias F4: [docs/pruebas/evidencias/](docs/pruebas/evidencias/)
- Informe final F7: [docs/pruebas/evidencias/f7_informe_final.md](docs/pruebas/evidencias/f7_informe_final.md)

El resumen PDF se puede regenerar con `python scripts/generate_pdf.py` en un entorno que tenga instalada la dependencia opcional `reportlab`. No es necesaria para ejecutar la aplicación ni las suites.
