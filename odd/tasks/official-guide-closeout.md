# Official-guide closeout
Objective: execute the gaps found against the official UPCh guide, starting with authorization.
Branch: fix/audit-closeout | baseline: f68b5d2 + previously verified patch SHA256 315A4BC50E4814C05A34E76513678B786A360FA9561AB72870580CA24B6110D2 | local patch only, no publication or builds.

## Specs
- **S1 — Authorization.** "entonces empeiza con la ejecutcion": implement the confirmed §7.6/RD-14 gap first. Student reads only their own record; advisor only records linked by a current assignment; coordination keeps its inventory and filters. Missing role identity and unrelated objects fail closed. Preserve existing visible list shape, pagination, and mutations. Test negative cases and query scoping.
- **S2 — Layering.** Move graph recommendation/contact coordination out of the HTTP controller; no direct Neo4j driver use by the controller. Preserve route/response contracts, error semantics, role checking, bound queries and separation of missing vs unavailable. Cover unchanged behavior.
- **S3 — Operation catalogue.** Apply §7.5: identifier, purpose, engine(s), real inputs and validation, expected output, normal/boundary/error cases, evidence mapping and clear unverified cases. Do not claim that documentation itself ran an operation or change archived results.
- **S4 — Coherent deliverable.** Replace or update the stale project overview PDF, repair clipping and outdated setup/evidence, visually verify if regenerated, preserve historical evidence separately. The official PDF and original working tree are read-only.
- **S5 — I-01.** “no que si muestere cimplaeros a fines e suna expepcio”: one self-only student view from PostgreSQL, MongoDB and Neo4j, retaining each source status and retry. RD-14 exception only for active peer display name and shared competence labels in this view; never expose identifiers or other records.

## Tasks
- [x] T1 · S1 · delegated direct, independent backend authorization unit · Risk: item 2; verified locally
- [x] T2 · S2 · delegated direct, independent graph layering unit · Risk: item 3; verified locally
- [x] T3 · S3 · delegated direct, independent catalogue/documentation unit · verified locally
- [x] T4 · S4 · inline; generated and visually verified on both pages
- [x] T5 · S5 · delegated backend and UI with disjoint surfaces; 124 Python, 7 Node, 2 Chromium; independent scoped review found no material blocker
- [x] T6 · S1–S4 · 119 tests and independent scoped verification; apply-checked cumulative patch; no original-checkout edits

## Log
- L1: entonces empeiza con la ejecutcion
- L2: Reopened implementation after comparison with the local official document. Previous 44-file patch is an existing baseline, not a change to discard. Retain old evidence and report which current checks actually run. No builds.
- L3: Student list and detail share the PostgreSQL role predicate, and graph coordination is in an application service. The independent verifier confirmed the focused unit suite (31 passed) and rechecked the sole catalogue engine-description blocker after correction.
- L4: The prior 19/19 artifact was a false positive because OP-INT-01 exited 1 after a consistency failure. The gate now rejects a nonzero exit. Pruning deletes only the corresponding derived offer and empty project projection; native graph relationships and data are preserved. Live isolated tests confirmed both conditions.
- L5: The final Python unit, persistence and integration suite passed 119 tests. The new direct 19/19 catalogue independently records OP-INT-01 with exit 0 and OP-REL-07 with RR002. Current evidence is stored separately from the archives. E2E and performance were not rerun; no builds or GitHub Actions.
- L6: The two-page replacement PDF was rendered and visually verified. I-01 remains explicitly out of this implementation tranche; existing proposal cannot justify disclosing a different student's identifying data against RD-14.
- L7: no que si muestere cimplaeros a fines e suna expepcio
- L8: I-01 now limits its affinity exception to active peers' names and shared competence labels. The local API suite exercised rejection of another role and ignored a supplied peer ID. The independent verifier passed focused unit and synthetic service checks; its separate HTTP harness did not complete. Chromium verified the normal view and retry after partial failure. No build or catalogue rerun in this tranche.
