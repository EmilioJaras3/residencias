# Prompts LLAMATIVOS para imágenes del póster (cubren más temas, menos texto)

Estilo: visual impactante, profesional, con más elementos pero limpio. Cada imagen cubre varios temas para reducir texto. Usa en Midjourney, DALL-E 3, Stable Diffusion, Leonardo.ai, Bing Image Creator, etc.

---

## PROMPT 1 — Infografía completa del proyecto (una sola imagen, todo el póster en visual)

```
Wide infographic poster (16:9) for a university data engineering project. Dark navy background with glowing blue-cyan accents. Modern, clean, professional. No photographs of people.

Layout: 3 columns connected by glowing data flow lines.

LEFT COLUMN - "El Problema":
- Icon 1: broken chain link (sin fuente única de verdad)
- Icon 2: scattered papers (expedientes dispersos)
- Icon 3: two people with question mark (sin control de cupo)
- Icon 4: warning triangle with exclamation (sin trazabilidad de fallos)
- Arrow pointing right to center.

CENTER COLUMN - "La Solución":
- Top: "PostgreSQL" cylinder (blue) labeled "Fuente de verdad" with sub-labels: identidad, catalogo, estado, outbox.
- Middle: "MongoDB" document stack (green) labeled "Expedientes y rubricas" with sub-labels: reportes, evaluaciones, versiones.
- Bottom: "Neo4j" network graph (teal) labeled "Competencias y contactos" with sub-labels: TIENE, REQUIERE, CONOCE, VINCULADO, OFRECE.
- Between them: glowing arrows labeled "Outbox" with circular reconcile icon.
- Small badge: "56 pruebas OK" in green.

RIGHT COLUMN - "Resultados":
- Bar chart: "Pruebas 56/56", "Catalogo 19/19", "API 10/10", "p95 <= 236ms".
- Small flow diagram: "Neo4j caido -> diff detecta -> reconcile repara -> diff limpio".
- Small badge: "Monitoreo (2) > Cartografia (1)" for G-01.
- Small badge: "Mateo -> Ana -> Andina (2 saltos)".

Bottom banner: "RedResidencias UPCH" in large text, "Integracion transaccional de bases de datos heterogeneas" subtitle, QR code placeholder, "github.com/EmilioJaras3/residencias".

Style: dark theme, glowing accents, glassmorphism cards, clean sans-serif typography, data visualization aesthetic. Professional academic poster. Spanish labels. No clutter.
```

---

## PROMPT 2 — Flujo de asignación + outbox (proceso completo en una imagen)

```
Wide horizontal flow diagram (16:9) on dark navy background with blue-cyan glowing accents. Clean, modern, professional infographic.

Flow from left to right, 5 stages connected by glowing arrows:

Stage 1 "Solicitud": Icon of a student document. Label: "Estudiante ACTIVO solicita asignacion".
Stage 2 "Validacion": Icon of a shield with checkmark. Label: "fn_crear_asignacion: FOR UPDATE, cupo, unicidad activa, estudiante activo, proyecto abierto".
Stage 3 "PostgreSQL": Blue cylinder icon. Label: "Fuente de verdad: asignacion creada + evento outbox en la misma transaccion".
Stage 4 "Proyeccion": Three small icons in a row: MongoDB document (expediente creado), Neo4j graph (arista OFRECE_PROYECTO), with a circular arrow (reconcile) below.
Stage 5 "Verificacion": Icon of a checkmark in a circle. Label: "diff: coherente. reconcile: repara si hay divergencia."

Below the flow: a small "Falla parcial" sub-diagram: "Neo4j caido -> evento queda pending -> reinicio -> reconcile repara -> diff limpio".

Bottom: metric badges in a row: "56/56 pruebas OK", "p95 <= 236ms", "19/19 catalogo", "10/10 API", "Concurrencia: 1 commit + 1 RR001".

Style: dark theme, glowing blue-cyan arrows, glassmorphism stage cards, clean typography. Professional. Spanish labels. No photographs.
```

---

## PROMPT 3 — Metodología + Justificación + Resultados (todo en una imagen)

```
Wide academic poster section (16:9) on white background with blue accent (#2563EB). Clean, minimal, professional. Three columns.

LEFT COLUMN - "Metodologia (que se hizo)":
- 7 numbered steps in a vertical list with small icons:
  1. Modelado: identidad tipada, 3 modelos
  2. Arquitectura: capas, outbox, stack
  3. Bases: DDL, validadores, semilla, bootstrap
  4. Primitiva transaccional: bloqueo, validacion, cupo
  5. Backend: repos, servicios, routers, auth
  6. Frontend: Vue 3, 3D, scrollytelling
  7. Pruebas: 56 casos, catologos, falla parcial
- Below: "Decisiones: PostgreSQL (transaccional), MongoDB (semiestructurado), Neo4j (grafos), FastAPI (OpenAPI), Vue 3 (ecosistema)."

CENTER COLUMN - "Justificacion (por que)":
- Title "Persistencia poliglota [Fowler 2011]" with a small balance icon: left "Un solo motor" (small), right "Tres motores especializados" (larger, blue).
- Below: "Outbox transaccional [Richardson]" with a small flow icon.
- Below: "Kleppmann: Designing Data-Intensive Applications" with a small book icon.
- Below: "Newman: Building Microservices" with a small book icon.
- Below: "Pertinencia: tecnologica, operativa, academica, social" as 4 small badges.

RIGHT COLUMN - "Resultados (que se encontro)":
- Title "Resultados clave" with a small trophy icon.
- 4 metric cards: "56/56 pruebas OK", "19/19 catalogo directo", "10/10 catalogo API", "p95 <= 236ms".
- Below: "G-01: Monitoreo (2 coincidencias) > Cartografia (1)" with a small bar chart.
- Below: "Ruta: Mateo -> Ana -> Andina (2 saltos)" with a small path diagram.
- Below: "Falla parcial: Neo4j caido -> diff detecta -> reconcile repara -> diff limpio" with a small flow.
- Below: "Limitaciones: UI basica, backend sincronico, sin paginacion, CI/CD solo configurado."

Style: clean, professional, white background, blue accent, sans-serif. Each column clearly separated. Spanish labels. No photographs. Include small icons for each technology.
```

---

## Notas

- **Prompt 1** cubre TODO el póster en una sola imagen (infografía completa).
- **Prompt 2** cubre el flujo de asignación + outbox + falla parcial.
- **Prompt 3** cubre metodología + justificación + resultados en 3 columnas.
- Todos en inglés porque los generadores funcionan mejor así.
- Cada imagen cubre varios temas para reducir texto en el póster.
- Si tienes saldo en OpenCode o API key de fal.ai, puedo generar las imágenes automáticamente.
- Para el QR, usa un generador gratuito con el enlace `https://github.com/EmilioJaras3/residencias`.
- Si quieres aún más detalle en alguna imagen, dime qué sección y la ajusto.
