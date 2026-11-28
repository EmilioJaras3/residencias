# F7 — Inventario de pruebas y estado de reproducción

Este documento distingue las capturas históricas de la verificación local del parche de auditoría. La verificación se ejecutó el 27 de noviembre de 2026 sobre la base `f68b5d2` con el parche aplicado en una copia de trabajo, usando un proyecto Compose aislado con tres motores. Los JSON históricos se conservan sin cambios.

## Inventario y estado

| Tipo | Fuente | Estado en este cierre |
|---|---|---|
| Unitarias y API | `tests/unit`, `tests/integration` | 61 aprobadas; incluye rollback cuando falla el evento y concurrencia de reportes del mismo periodo. |
| Persistencia por motor y coherencia cruzada | `database` | 38 aprobadas contra los tres motores. |
| Catálogo directo | `scripts/run_catalog.py` | La ejecución del 27 de noviembre confirmó RR002 para OP-REL-07. El conteo 19/19 anterior no era válido: OP-INT-01 devolvió código 1 pese a figurar como aprobado. El runner actualizado exige código cero. |
| Catálogo API | `scripts/run_catalog_api.py` | 10/10 con comprobaciones de contenido y autorización. |
| Falla parcial | `scripts/simulate_partial_failure.py` | Se observó `partial/pending`, una arista faltante al volver Neo4j y una reparación; el diff final fue coherente. |
| Rendimiento básico | `scripts/measure_performance.py` | Veinte muestras por endpoint, solicitudes secuenciales con intervalo de 600 ms. Es una medición local, no una prueba de carga. |
| UI y cliente HTTP | `tests/e2e`, `frontend/tests/api.test.mjs` | 10 E2E en Chromium y 3 pruebas del cliente aprobadas. |

La verificación no ejecutó un build ni GitHub Actions. Las capturas nuevas guardan la revisión base y el indicador de copia modificada; no se atribuyen al commit base sin el parche.

## Verificación posterior al cotejo con la guía oficial

Se volvieron a sembrar los tres motores en un entorno local descartable. La ejecución de `pytest database tests/unit tests/integration -q` pasó **119 pruebas**, incluidas las restricciones de lectura por rol y la preservación de relaciones nativas al retirar una proyección Neo4j. No se volvió a ejecutar E2E ni a medir rendimiento en este cierre.

El [catálogo directo nuevo](f5_catalogo_20261128T011710Z.json) pasó **19/19**: `OP-INT-01` devolvió **0** con identidades y proyecciones coherentes y `OP-REL-07` confirmó **RR002**. Conserva separado el resultado anterior con el falso positivo.

## Verificación de I-01: perfil integrado y compañeros afines

En el entorno local aislado pasaron **124 pruebas de Python** (persistencia, unitarias e integración), **7 pruebas del cliente** y **2 pruebas E2E focalizadas en Chromium**. La API devuelve los datos del estudiante autenticado y limita cada compañero activo a nombre y competencias compartidas. En el navegador se verificaron la visualización de compañeros y la conservación de datos propios ante una falla parcial, seguida de la recuperación al reintentar. No se volvió a ejecutar el catálogo completo, la suite E2E completa ni la medición de rendimiento para esta ampliación; tampoco se ejecutó un build.

## Verificación final con I-01

En la misma versión funcional con I-01, una nueva ejecución local aprobó el [catálogo directo 19/19](f5_catalogo_20261128T014903Z.json), el [catálogo API 10/10](f7_catalogo_api_20261128T014909Z.json) y la suite completa de Chromium (**12/12**). La demostración automatizada incluyó iniciar sesión como estudiante, abrir «Mi perfil», ver compañeros afines y recuperar esa información tras simular una falla parcial.

La [medición local](f7_rendimiento_20261128T015053Z.json) completó 100 solicitudes válidas (20 por endpoint, cinco endpoints, concurrencia 1 e intervalo de 600 ms). Los p95 observados estuvieron entre **15,28 y 89,73 ms**; no es una prueba de carga y no mide por separado `/api/profile/me`. No se realizó un build ni un despliegue.

## Reproducibilidad local

Use `.env.example` como plantilla, complete los valores de prueba y mantenga `.env` fuera de Git. Inicie Compose con el mismo `.env` que usa el bootstrap y ejecute `scripts/seed_accounts.py` antes de las pruebas de API y de navegador. Para aislar el entorno, defina un `COMPOSE_PROJECT_NAME` único y puertos locales libres; no ejecute pruebas de escritura contra motores compartidos.

Suites recomendadas: `pytest tests/unit -q` para pruebas unitarias y `pytest database tests/integration -q` para persistencia e integración con motores. E2E se ejecuta por separado con `pytest tests/e2e --browser chromium -q` después de iniciar la API y la interfaz.

La nueva medición de rendimiento registra commit, plataforma, método secuencial, población de muestras, concurrencia y límites; no registra valores de configuración ni secretos. Los reportes de rendimiento solo se regeneran cuando la ejecución real termina con respuestas válidas y estado saludable.

## Evidencia histórica preservada

Se conservan íntegramente los JSON anteriores como evidencia histórica, sin editar ni re-etiquetar sus valores. Sus conteos y resultados deben contrastarse con una reproducción actual antes de presentarlos como verificados.
