# RedResidencias audit closeout
Objective: fix verified gaps and make evidence reproducible, without replacing unverified results with new claims.
Branch: fix/audit-closeout | baseline: f68b5d2 | delivery: ask-on-risk (local work units only; no publishing) | verification: pytest, targeted static checks; no builds.
Forecast: >400 authored lines across independent slices. RDD: off (explicit global setting; not changed).

## Specs
- **S1 — Scope.** “corrije todo maybe son datos inventados  todos los puntos hayh que correjitps” — fix the confirmed audit findings, preserve original data and user changes, and identify what cannot be reproduced rather than asserting fabricated results.
- **S2 — Synchronization.** “¿El outbox es transaccional de verdad? ¿La reconciliación es automática o manual?” — persist each relational change and event in one commit; make pending writes explicit; recovery must be safe for dispatcher interruption and native MongoDB content. Report the scope of manual reconciliation honestly.
- **S3 — Domain and API.** “Detectar inconsistencias entre documentación y código.” — align expediente role/object access and CSRF protection with the written policy; enforce one report per month through a race-safe write; do not create an expediente on read. Validate meaningful errors, including database unavailability.
- **S4 — Evidence and reproducibility.** “Verificar que no hay datos inventados en las evidencias.” — fix false positives and case fixtures; distinguish executed historical evidence, test inventories and results pending reproduction; update outdated launch/test paths, CI and local smoke-test instructions. Do not present measurements or pass counts without execution.
- **S5 — UI and integration proof.** “¿La UI es funcional o solo decorativa?” — use the API’s explicit pending/unavailable states; verify user-visible expected results, not just the presence of a table; record verifiable integration evidence or its status.

## Tasks
- [x] T1 · S2 · delegated direct (independent backend synchronization unit) · Risk: 1, 3, 4 · verified locally; no commit
- [x] T2 · S3 · delegated direct (independent expediente and health unit; assignments seams parent-owned) · Risk: 2, 3, 4 · verified locally; no commit
- [x] T3 · S4 · delegated direct (independent catalogs and reproducibility unit) · Risk: 5 · verified locally; no commit
- [x] T4 · S2, S5 · inline after backend contract · Risk: 3 · verified locally; no commit
- [x] T5 · S1, S4, S5 · inline evidence reconciliation and independent verification · locally verified; exported as an apply-checked patch (not committed or published)

## Log
- L1: corrije todo maybe son datos inventados  todos los puntos hayh que correjitps
- L2: The original branch is already two commits ahead of the public audit. Do not edit the original. The user's unstaged script change selects ASESOR_EMPRESARIAL_ANDINA for the duplicate case; preserve that exact intent.
- L3: Global RDD is off. Isolated clone is clean. Python runtime dependencies are available via the original read-only venv site-packages; the original checkout and venv are not edit surfaces.
- L4: 38 database cases passed on the three isolated motors. Final Pytest unit/API integration suite: 61 passed, including an induced outbox insert failure against PostgreSQL and concurrent monthly report writes against MongoDB. Node client suite: 3 passed. Browser E2E: 10 passed.
- L5: The first live outage exposed a native PostgreSQL UUID used to match a string key in Neo4j. After a RED/GREEN regression and UUID normalization, the outage reproduced successfully: partial/pending is explicit, the expected edge is missing after reconnect, one repair occurs and diff is clean. Both catalogs passed (19/19, 10/10), with OP-REL-07=RR002; performance sample ran with 20 requests per endpoint and an interval of 600 ms.
- L6: Independent verifier checked baseline and candidate in fresh scratch; its typed conflict finding was corrected and independently rechecked. No builds, GitHub Actions, remote operations, or changes to the original checkout. The exported patch targets f68b5d2 plus the known original unstaged one-line catalog edit.
