# RedResidencias UPCH

Aplicación web para gestionar residencias profesionales y servicio social. Una sola aplicación conectada por API a tres repositorios especializados: PostgreSQL (fuente de verdad), MongoDB (expedientes y rúbricas) y Neo4j (competencias y contactos).

## Requisitos

- Docker Desktop con las imágenes ya disponibles (PostgreSQL 16, MongoDB 8, Neo4j 2026.10).
- Python 3.13 y Node 24 (o superiores compatibles).
- Un archivo `.env` basado en `.env.example` con contraseñas locales.

## Puesta en marcha

```powershell
# 1. Entorno
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
# Edite .env y reemplace los marcadores por contraseñas locales.

# 2. Motores
docker compose up -d --wait

# 3. Python
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt

# 4. Bases y cuentas
.\.venv\Scripts\python.exe scripts\bootstrap.py
.\.venv\Scripts\python.exe scripts\seed_accounts.py
.\.venv\Scripts\python.exe scripts\check_consistency.py

# 5. Backend (terminal 1)
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8001

# 6. Frontend (terminal 2)
cd frontend
npm install
npm run dev
```

La interfaz queda en `http://127.0.0.1:5173` y la API en `http://127.0.0.1:8001`. La documentación OpenAPI está en `http://127.0.0.1:8001/docs` y exportada en `docs/api/openapi.json`.

## Credenciales de demostración (solo desarrollo)

Contraseña para todas las cuentas: `RedResidencias2026!` (configurable con `SEED_PASSWORD`).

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

```powershell
.\.venv\Scripts\python.exe -m pytest database backend\tests -v
.\.venv\Scripts\python.exe scripts\run_catalog.py
.\.venv\Scripts\python.exe scripts\run_catalog_api.py
```

Resultado esperado: `46 passed` en pytest, `19/19` en el catálogo directo y `10/10` en el catálogo contra la API.

## Estructura

- `database/`: DDL, semilla, validadores, restricciones, consultas y pruebas por motor.
- `backend/`: API FastAPI por capas (repos, services, routers), autenticación, outbox, diff/run/reconcile.
- `frontend/`: UI Vue 3 + TypeScript + Vite.
- `scripts/`: bootstrap, verificación cruzada, catálogos, simulación de falla parcial, rendimiento, exportación OpenAPI.
- `docs/`: modelos, arquitectura, decisiones, estado, walkthrough e informes de evidencia.

## Puertos

- PostgreSQL `55433`, MongoDB `57018`, Neo4j `57688`, API `8001`, frontend `5173`.

## Más información

- Estado por fase: [docs/estado.md](docs/estado.md)
- Recorrido de implementación: [walkthrough.md](walkthrough.md)
- Plan de F4: [implementation_plan.md](implementation_plan.md)
- Evidencias F4: [docs/pruebas/evidencias/](docs/pruebas/evidencias/)
- Informe final F7: [docs/pruebas/evidencias/f7_informe_final.md](docs/pruebas/evidencias/f7_informe_final.md)
