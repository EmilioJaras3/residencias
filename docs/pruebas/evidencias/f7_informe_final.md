# F7 — Informe final de pruebas

25 de noviembre de 2026 · RedResidencias UPCH · F0–F7 cerradas.

## Matriz de tipos de prueba

| # | Tipo | Evidencia | Casos | Resultado |
|---|---|---|---:|---|
| 1 | Unitarias de repositorios/servicios | `backend/tests/test_api.py` | 8 | 8/8 |
| 2 | Integración por motor | `docs/pruebas/evidencias/f4_postgresql.md`, `f4_documental.md`, `f4_grafo.md` | 30 | 30/30 |
| 3 | Integración cruzada | `docs/pruebas/evidencias/f4_bootstrap.md` + `f4_pruebas.md` | 8 | 8/8 |
| 4 | Catálogo de operaciones directo | `docs/pruebas/evidencias/f5_catalogo.json` | 19 | 19/19 |
| 5 | Catálogo contra la API | `docs/pruebas/evidencias/f7_catalogo_api.json` | 10 | 10/10 |
| 6 | Falla parcial y reconciliación | `docs/pruebas/evidencias/f7_falla_parcial.json` | 1 | OK |
| 7 | Rendimiento básico | `docs/pruebas/evidencias/f7_rendimiento.json` | 5 endpoints × 20 | p95 ≤ 236 ms |

## Suite automatizada

Comando:

```powershell
.\.venv\Scripts\python.exe -m pytest database backend\tests -v
```

Resultado: `46 passed, 3 warnings` en 17.24 s. Las advertencias son deprecaciones de FastAPI (`on_event`), no fallos.

## Tipos cubiertos por la guía

- **Unitarias:** servicios y repositorios con motores reales (no mocks) para asignación, expediente, recomendación, outbox.
- **Integración:** restricciones, validadores, MERGE idempotente, cupo con `FOR UPDATE`, rollback explícito.
- **Negativas:** FK inexistente, matrícula duplicada, cupo cero, asesor empresarial de otra empresa, proyecto cerrado, estudiante egresado, asignación duplicada, periodo inválido, campo extra, `schema_version` double, `pg_id` duplicado, identidad cruzada, nodo huérfano, arista con dirección incorrecta.
- **Concurrencia:** `test_concurrencia_ultimo_cupo` demuestra que dos solicitudes por el último cupo producen un solo commit y un rechazo `RR001`.
- **Consistencia:** `check_consistency.py` y `test_coherence.py` verifican identificadores y proyecciones entre los tres motores.
- **Falla parcial:** se detiene Neo4j, se crea un proyecto, el diff reporta la arista faltante, se reinicia Neo4j y `reconcile` repara; el diff final queda limpio.
- **Rendimiento:** medición de 20 repeticiones por endpoint; el más lento es recomendación (p95 235.94 ms) y diff (p95 189.15 ms).

## Evidencias generadas

- `docs/pruebas/evidencias/f0_versiones.md`
- `docs/pruebas/evidencias/f4_bootstrap.md`, `f4_postgresql.md`, `f4_documental.md`, `f4_grafo.md`, `f4_pruebas.md`
- `docs/pruebas/evidencias/f5_catalogo.json`
- `docs/pruebas/evidencias/f7_falla_parcial.json`, `f7_rendimiento.json`, `f7_catalogo_api.json`

## Conclusión

Las tres bases quedan operativas, coherentes e idempotentes; la API expone CRUD, flujos integrados, outbox, diff, run y reconcile; la UI Vue permite operar por rol; y todas las pruebas automatizadas pasan contra motores reales.
