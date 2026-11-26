# 3 Prompts SUPER MINIMALISTAS para generar imágenes del póster

Estilo: minimalista, limpio, mucho espacio en blanco, tipografía sans-serif, paleta de 2-3 colores, sin decoración innecesaria, sin gradientes complejos, sin glassmorphism. Estilo Apple/keynote: elegante, sobrio, directo.

Usa estos prompts en Midjourney, DALL-E 3, Stable Diffusion, Leonardo.ai, Bing Image Creator, o cualquier generador.

---

## PROMPT 1 — Póster completo (layout minimalista)

```
Minimalist academic poster layout, white background, black text, single accent color blue (#2563EB). 
Clean grid layout with generous white space. Sans-serif font (Inter or Helvetica). No gradients, no shadows, no glassmorphism.

Sections from top to bottom:

TOP: Title in large bold black text: "Integracion transaccional de bases de datos heterogeneas para gestion de residencias profesionales". 
Subtitle: "RedResidencias UPCH". Author names and institution in gray small text below.

LEFT (30%):
- "Planteamiento" with a simple line diagram: 3 disconnected circles (fragmented data) -> arrow -> 1 unified circle (unified). Below 4 short bullets in gray text.
- "Justificacion" with 4 short lines: "Persistencia poliglota (Fowler 2011)", "Outbox transaccional (Richardson)", "Kleppmann: Data-Intensive Apps", "Newman: Building Microservices". Small monochrome icons for PostgreSQL, MongoDB, Neo4j.

CENTER (40%):
- "Metodologia" with a simple 7-step numbered list (1-7) in black text, no decoration.
- "Arquitectura" as a simple layered diagram: 4 horizontal rectangles stacked, each labeled: UI (Vue), API (FastAPI), Servicios, Bases (PG/Mongo/Neo4j). Thin blue arrows between layers.
- "Resultados" with a simple table: "Pruebas 56/56 OK | Catalogo 19/19 OK | API 10/10 OK | p95 <= 236ms". Clean monospace numbers.

RIGHT (30%):
- "Funcionalidades" as a simple bulleted list (6 items, short).
- "Referencias" as a numbered list [1]-[10] in small gray text.
- QR code placeholder (black and white, square) with text "Repositorio" below.
- "Limitaciones" as 3 short bullets in gray.

Style: white background, black text, blue accent only for titles and key numbers. No shadows, no glass, no gradients. Clean, editorial, Apple keynote style. All text in Spanish.
```

---

## PROMPT 2 — Diagrama de arquitectura (minimalista)

```
Minimalist technical architecture diagram on white background. Black lines, blue accent (#2563EB) for arrows and highlights. Sans-serif labels. No gradients, no 3D, no shadows.

Layout: 4 horizontal layers stacked vertically, each a simple rectangle with thin border:

Layer 1: "Interfaz Web (Vue 3 + TypeScript)" - small browser icon.
Layer 2: "API REST (FastAPI)" - small boxes: /students, /projects, /assignments, /expedientes, /graph, /outbox.
Layer 3: "Servicios y Repositorios" - boxes: auth, assignment, outbox, diff, reconcile.
Layer 4: Three database boxes side by side: "PostgreSQL" (Fuente de verdad), "MongoDB" (Expedientes), "Neo4j" (Competencias).

Between layers: thin vertical arrows. Between Layer 3 and 4: a highlighted "Outbox" box with a circular arrow.

Left side (small): vertical flow "Flujo de asignacion": Estudiante -> Proyecto -> Asesor -> fn_crear_asignacion -> Outbox -> Proyeccion.

Right side (small): "Falla parcial": Neo4j caido -> diff detecta -> reconcile repara -> diff limpio.

Bottom: small legend: blue = PostgreSQL, gray = MongoDB, dark gray = Neo4j.

Style: clean, minimal, white background, black text, blue accent only. Like a textbook diagram. Spanish labels.
```

---

## PROMPT 3 — Resultados y pruebas (minimalista, con gráficas)

```
Minimalist data visualization poster section on white background. Black text, blue accent (#2563EB) for bars and highlights. Clean charts, no decoration, no 3D effects.

Layout: 2x2 grid of simple chart cards, each with a title and a clean chart.

Card 1 - "Pruebas automatizadas": Simple horizontal bar chart. 6 bars: Relacionales (13), Documentales (9), Grafo (8), Coherencia (8), Unitarias (6), E2E (4). All bars blue. Label "56/56 OK" in bold below.

Card 2 - "Catalogo de operaciones": Two horizontal bars side by side: "Directo: 19/19 OK" and "API: 10/10 OK". Both full blue bars. Green checkmark at the end.

Card 3 - "Rendimiento (p95)": Simple bar chart with 5 bars: Health (149ms), Students (59ms), Projects (20ms), Recomendacion (236ms), Diff (189ms). Blue bars. Caption below: "p95 = percentil 95. Menor tiempo es mejor."

Card 4 - "Falla parcial y reconciliacion": Simple 4-step flow with arrows: "Neo4j detenido" (red dot) -> "diff detecta arista faltante" (yellow dot) -> "reconcile repara" (blue dot) -> "diff limpio OK" (green dot).

Below the grid: 4 metric badges in a row: "56 pruebas OK", "19/19 catalogo", "10/10 API", "p95 <= 236ms". Clean, minimal, no shadows.

Style: white background, black text, blue accent for bars and key numbers. Like an Apple keynote slide. Spanish labels. No photographs, no 3D, no gradients.
```

---

## Notas

- **Estilo minimalista:** fondo blanco, texto negro, un solo color de acento (azul #2563EB). Sin sombras, sin glassmorphism, sin gradientes complejos. Inspirado en Apple keynote y diseño editorial.
- **Prompt 1** genera el póster completo.
- **Prompt 2** genera el diagrama de arquitectura (para Metodología).
- **Prompt 3** genera las gráficas de resultados (para Resultados).
- Todos en inglés porque los generadores funcionan mejor así.
- Si tienes saldo en OpenCode, puedo generar las imágenes automáticamente con `generate_image`.
- Para el QR, usa un generador gratuito con el enlace `https://github.com/EmilioJaras3/residencias`.
- Si quieres aún más minimalismo, agrega al final de cada prompt: "Ultra minimal, lots of white space, no decorative elements, clean typography only."
