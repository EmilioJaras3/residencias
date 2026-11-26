# 3 Prompts sobrios y académicos (cubren más temas, menos texto, sin excesos)

Estilo: sobrio, académico, profesional. Fondo blanco o gris muy claro. Tipografía sans-serif limpia. Acento azul oscuro (#1E40AF). Sin neón, sin glassmorphism, sin gradientes complejos, sin efectos brillantes. Como un artículo de revista científica.

Usa en Midjourney, DALL-E 3, Stable Diffusion, Leonardo.ai, Bing Image Creator, etc.

---

## PROMPT 1 — Póster completo (sobrio, académico)

```
Clean academic poster layout on white background with dark blue accent (#1E40AF). 
Professional, sober, no flashy effects. Sans-serif font. Generous white space. 16:9 format.

Layout: 3 columns with thin gray dividers.

LEFT COLUMN (30%):
- "Planteamiento del problema" with a simple 2x2 grid of 4 small icons (monochrome, thin line style): 
  1) broken link (sin fuente unica), 2) scattered papers (expedientes dispersos), 
  3) two people with question mark (sin cupo concurrente), 4) warning triangle (sin trazabilidad).
  Below: 4 short lines in gray text, one per icon.
- "Justificacion" with 4 short lines: "Persistencia poliglota (Fowler 2011)", "Outbox transaccional (Richardson)", 
  "Kleppmann: Data-Intensive Apps", "Newman: Building Microservices". 
  Small monochrome database icons (PostgreSQL, MongoDB, Neo4j) below.

CENTER COLUMN (40%):
- "Metodologia" with a simple numbered list 1-7 in black text, no decoration.
- "Arquitectura" as a simple layered diagram: 4 horizontal rectangles stacked, 
  thin borders, labels: UI (Vue), API (FastAPI), Servicios, Bases (PG/Mongo/Neo4j). 
  Thin dark blue arrows between layers. Small "Outbox" label with circular arrow.
- "Resultados" with a clean table (no borders, just alignment): 
  "Pruebas: 56/56 OK | Catalogo: 19/19 OK | API: 10/10 OK | p95: <= 236ms".
  Below: 2 small bar charts (blue bars on white): one for pruebas por categoria, one for rendimiento.

RIGHT COLUMN (30%):
- "Funcionalidades" as a simple bulleted list (6 items, short, gray text).
- "Referencias" as numbered list [1]-[10] in small gray text.
- QR code (black and white, square) with text "Repositorio" below.
- "Limitaciones" as 3 short bullets in gray.

Bottom banner: "RedResidencias UPCH" in bold black, subtitle in gray, no decoration.

Style: white background, black text, dark blue accent only for titles and key numbers. 
No shadows, no glass, no gradients, no glow. Clean, editorial, academic journal style. 
Spanish labels. No photographs.
```

---

## PROMPT 2 — Diagrama de arquitectura (sobrio)

```
Minimalist technical architecture diagram on white background. Black lines and text, dark blue accent (#1E40AF) for arrows and highlights. Sans-serif labels. No gradients, no 3D, no shadows, no glow.

Layout: 4 horizontal layers stacked vertically, each a simple rectangle with thin gray border:

Layer 1: "Interfaz Web (Vue 3 + TypeScript)" - small browser icon.
Layer 2: "API REST (FastAPI)" - small boxes: /students, /projects, /assignments, /expedientes, /graph, /outbox.
Layer 3: "Servicios y Repositorios" - boxes: auth, assignment, outbox, diff, reconcile.
Layer 4: Three boxes side by side: "PostgreSQL (Fuente de verdad)", "MongoDB (Expedientes)", "Neo4j (Competencias)".

Between layers: thin vertical arrows. Between Layer 3 and 4: a small "Outbox" label with circular arrow.

Left side (small text): vertical flow "Flujo de asignacion": Estudiante -> Proyecto -> Asesor -> Asignacion -> Outbox -> Proyeccion.

Right side (small text): "Falla parcial": Neo4j caido -> diff detecta -> reconcile repara -> diff limpio.

Bottom: small legend: blue = PostgreSQL, gray = MongoDB, dark gray = Neo4j.

Style: clean, minimal, white background, black text, dark blue accent only for arrows and highlights. Like a textbook diagram. Spanish labels. No photographs.
```

---

## PROMPT 3 — Resultados y pruebas (sobrio, con gráficas)

```
Minimalist data visualization poster section on white background. Black text, dark blue accent (#1E40AF) for bars and highlights. Clean charts, no decoration, no 3D effects, no shadows.

Layout: 2x2 grid of simple chart cards, each with a title and a clean chart.

Card 1 - "Pruebas automatizadas": Simple horizontal bar chart. 6 bars: Relacionales (13), Documentales (9), Grafo (8), Coherencia (8), Unitarias (6), E2E (4). All bars dark blue. Label "56/56 OK" in bold below.

Card 2 - "Catalogo de operaciones": Two horizontal bars: "Directo: 19/19 OK" and "API: 10/10 OK". Both full dark blue bars. Small checkmark at the end.

Card 3 - "Rendimiento (p95)": Simple bar chart with 5 bars: Health (149ms), Students (59ms), Projects (20ms), Recomendacion (236ms), Diff (189ms). Dark blue bars. Caption below: "p95 = percentil 95. Menor tiempo es mejor."

Card 4 - "Falla parcial y reconciliacion": Simple 4-step flow with arrows: "Neo4j detenido" -> "diff detecta arista faltante" -> "reconcile repara" -> "diff limpio OK". Clean text, no icons.

Below the grid: A summary row with 4 metric badges: "56 pruebas OK", "19/19 catalogo", "10/10 API", "p95 <= 236ms".

Style: white background, black text, dark blue accent for bars and key numbers. Like an academic journal figure. Spanish labels. No photographs, no 3D, no gradients, no glow.
```

---

## Notas

- **Estilo sobrio:** fondo blanco, texto negro, un solo acento azul oscuro (#1E40AF). Sin sombras, sin glassmorphism, sin gradientes, sin neón. Inspirado en artículos de revista científica y diseño editorial.
- **Prompt 1** genera el póster completo.
- **Prompt 2** genera el diagrama de arquitectura (para Metodología).
- **Prompt 3** genera las gráficas de resultados (para Resultados).
- Todos en inglés porque los generadores funcionan mejor así.
- Cada imagen cubre varios temas para reducir texto en el póster.
- Si quieres aún más minimalismo, agrega al final de cada prompt: "Ultra minimal, lots of white space, clean typography only, no decorative elements."
- Para el QR, usa un generador gratuito con el enlace `https://github.com/EmilioJaras3/residencias`.
