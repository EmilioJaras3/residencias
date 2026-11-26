# 3 Prompts completos para generar imágenes del póster

Estos 3 prompts están diseñados para generar imágenes que contengan TODA la información del proyecto, organizada como el profesor pidió: planteamiento con imagen, decisiones, gráficas, resultados telegrafiados, metodología y justificación con fuentes externas.

Usa estos prompts en Midjourney, DALL-E 3, Stable Diffusion, Leonardo.ai, Bing Image Creator, o cualquier generador.

---

## PROMPT 1 — Póster completo (layout principal)

```
Academic poster layout for a university data engineering project titled "Integracion transaccional de bases de datos heterogeneas para gestion de residencias profesionales". 

Design: clean dark theme with navy background, blue-cyan gradient accents, glassmorphism cards, modern typography. 16:9 wide format, suitable for printing on large poster paper.

Layout sections from top to bottom, left to right:

TOP BANNER: Title in large bold white text, subtitle "RedResidencias UPCH", author names placeholder, "Ingenieria en TI e Innovacion Digital - Universidad Politecnica de Chiapas - Comitan de Dominguez, Chiapas, Mexico".

LEFT COLUMN (30% width):
- "Planteamiento del problema" section with a diagram showing fragmented data (scattered papers, disconnected puzzle pieces) transitioning to a unified database sphere. Below: 4 bullet points: "Sin fuente unica de verdad", "Expedientes dispersos", "Sin control de cupo concurrente", "Sin trazabilidad de fallos parciales".
- "Justificacion" section with text: "Persistencia poliglota [Fowler 2011]: cada motor para lo que mejor resuelve. Outbox transaccional [Richardson]: consistencia eventual. Kleppmann: Designing Data-Intensive Applications. Newman: Building Microservices." Small logos/icons of PostgreSQL, MongoDB, Neo4j.

CENTER COLUMN (40% width):
- "Metodologia" section with a flow diagram: Modelado -> Arquitectura -> Bases de datos -> Backend y frontend -> Pruebas. Below: "Primitiva transaccional: creacion de asignacion bloquea el proyecto, valida estudiante activo, proyecto abierto, asignacion unica y cupo disponible (RR001-RR004)."
- "Arquitectura" diagram: UI (Vue) -> API (FastAPI) -> Servicios -> Repositorios -> PostgreSQL/MongoDB/Neo4j, with outbox arrow between them.
- "Resultados" section with 3 bar charts: "56/56 pruebas OK", "19/19 catalogo directo OK", "10/10 catalogo API OK". Below: "Concurrencia: 1 commit + 1 RR001. Falla parcial: diff detecta, reconcile repara. p95 <= 236ms."

RIGHT COLUMN (30% width):
- "Funcionalidades" section with icons and short text: CRUD por motor, flujos integrados, outbox diff/run/reconcile, autenticacion RBAC, recomendacion por competencias, ruta de contacto (2 saltos).
- "Referencias" section: [1] PostgreSQL docs, [2] MongoDB manual, [3] Neo4j docs, [4] FastAPI, [5] Vue.js, [6] Fowler Polyglot Persistence, [7] Richardson Outbox, [8] Kleppmann, [9] Richardson Microservices, [10] Newman Building Microservices.
- QR code placeholder with text "Escanear para ver el repositorio" and URL "github.com/EmilioJaras3/residencias".
- "Limitaciones" small text: UI basica, backend sincronico, sin paginacion, CI/CD solo configurado.

Style: professional academic poster, clean grid layout, no clutter, high contrast text on dark background, glowing blue-cyan accents, glassmorphism cards, subtle grid pattern background. No photographs of people. Include small icons for each technology (PostgreSQL elephant, MongoDB leaf, Neo4j graph). All text in Spanish.
```

---

## PROMPT 2 — Diagrama de arquitectura y flujo de datos

```
Technical architecture diagram for a multi-database web application. Dark background with blue-cyan gradient accents, clean lines, professional infographic style.

Center: A layered architecture diagram with 4 horizontal layers:
Layer 1 (top): "Interfaz Web (Vue 3 + TypeScript)" - show a browser window mockup with dashboard tabs.
Layer 2: "API REST (FastAPI)" - show endpoint boxes: /students, /projects, /assignments, /expedientes, /graph, /outbox.
Layer 3: "Servicios y Repositorios" - show service boxes: auth, assignment, outbox, diff, reconcile.
Layer 4 (bottom): Three database cylinders side by side:
  - PostgreSQL (blue elephant icon) labeled "Fuente de verdad: identidad, catalogo, estado, outbox"
  - MongoDB (green leaf icon) labeled "Expedientes y rubricas versionadas"
  - Neo4j (teal graph icon) labeled "Competencias, contactos, recomendacion"

Between Layer 3 and Layer 4: arrows showing data flow. A highlighted "Outbox" box with a circular arrow (reconcile) connecting all three databases.

Left side: "Flujo de asignacion" vertical flow: Estudiante -> Proyecto -> Asesor Academico -> Asesor Empresarial -> fn_crear_asignacion (FOR UPDATE) -> Outbox Event -> Proyeccion a Mongo y Neo4j.

Right side: "Falla parcial" flow: Neo4j caido -> diff detecta arista faltante -> reinicio -> reconcile repara -> diff limpio.

Bottom: Small legend with colors: blue=PostgreSQL, green=MongoDB, teal=Neo4j, orange=outbox.

Style: clean, minimal, no text overflow, readable at poster size. Spanish labels.
```

---

## PROMPT 3 — Resultados y pruebas (con gráficas)

```
Academic poster section showing test results and performance metrics for a multi-database integration project. Dark theme with blue-cyan accents, clean data visualization style.

Layout: 2x2 grid of chart cards, each with a title, a chart, and a short caption.

Card 1 - "Pruebas automatizadas": Bar chart showing 4 categories: Relacionales (13), Documentales (9), Grafo (8), Coherencia (8), Unitarias (6), E2E (4). Total: 56/56 OK. Green bars on dark background.

Card 2 - "Catalogo de operaciones": Two horizontal bars: "Directo: 19/19 OK" (full green bar) and "Contra API: 10/10 OK" (full green bar). Small icons for each operation type.

Card 3 - "Rendimiento (p95)": Bar chart with 5 bars: Health (149ms), Students (59ms), Projects (20ms), Recomendacion (236ms), Diff (189ms). Blue bars, lower is better. Caption: "p95 = percentil 95, el 95% de mediciones queda por debajo."

Card 4 - "Falla parcial y reconciliacion": Flow diagram with 3 steps: "Neo4j detenido" (red icon) -> "diff detecta arista faltante" (yellow) -> "reconcile repara" (green) -> "diff limpio (OK)". Arrow flow left to right.

Below the grid: A summary row with 4 metric badges: "56 pruebas OK", "19/19 catalogo", "10/10 API", "p95 <= 236ms".

Style: professional data visualization, readable numbers, consistent color palette (blue-cyan-green on dark navy). Spanish labels. No photographs.
```

---

## Notas de uso

- **Prompt 1** genera el póster completo (ideal para una sola imagen de referencia, pero el profesor pidió PPTX editable, así que úsalo como guía visual).
- **Prompt 2** genera el diagrama de arquitectura (ponlo en la sección de Metodología).
- **Prompt 3** genera las gráficas de resultados (ponlo en la sección de Resultados).
- Todos en inglés porque los generadores funcionan mejor así.
- Si tienes acceso a fal.ai (API key), puedo generar las imágenes automáticamente con el skill `fal-ai-media`.
- Si tienes saldo en OpenCode, puedo reintentar con `generate_image` (modelo minimax-h3-image).
- Para el QR, usa un generador gratuito como qr-code-generator.com con el enlace `https://github.com/EmilioJaras3/residencias`.
