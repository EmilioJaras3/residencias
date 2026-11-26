# Prompts para imágenes del póster (minimalistas, por sección)

Estos prompts generan imágenes para insertar en la plantilla PPTX. Cada imagen reemplaza texto, no lo repite. Estilo: minimalista, limpio, profesional.

Usa en Midjourney, DALL-E 3, Stable Diffusion, Leonardo.ai, Bing Image Creator, etc.

---

## 1. Planteamiento del problema (imagen explicativa, no texto)

```
Minimalist diagram showing 4 problems as 4 simple icons in a row: 
1) a broken link icon (no single source of truth), 
2) a scattered document icon (dispersed expedientes), 
3) two people with a question mark (no concurrent cupo control), 
4) a warning triangle (no partial failure traceability). 
Below each icon: a one-word label in Spanish. White background, black icons, blue accent (#2563EB) for the 4th icon. Clean, no decoration, infographic style.
```

---

## 2. Arquitectura (diagrama de capas)

```
Minimalist layered architecture diagram on white background. 4 horizontal rectangles stacked vertically with thin black borders:
Layer 1: "Interfaz Web (Vue 3)" with small browser icon.
Layer 2: "API REST (FastAPI)" with small boxes: /students, /projects, /assignments, /expedientes.
Layer 3: "Servicios y Repositorios" with small boxes: auth, assignment, outbox.
Layer 4: Three boxes side by side: "PostgreSQL", "MongoDB", "Neo4j".
Thin blue arrows between layers. A circular arrow labeled "Outbox" connecting the 3 databases at the bottom.
Clean, no shadows, no gradients. Black text, blue accent for arrows. Spanish labels.
```

---

## 3. Flujo de expedientes (MongoDB)

```
Minimalist flow diagram on white background showing how an expediente flows:
"Estudiante" -> "Asignacion" -> "Reporte mensual" -> "Evaluacion (asesor)" -> "Rubrica versionada".
Each step is a simple rounded rectangle with an icon. Thin blue arrows between steps. 
Monochrome, clean, no decoration. Spanish labels.
```

---

## 4. Resultados (gráficas)

```
Minimalist bar chart on white background. Title "Resultados de pruebas" in bold black. 
4 horizontal bars: "Pruebas: 56/56 OK" (full blue bar), "Catalogo directo: 19/19 OK" (full blue bar), 
"Catalogo API: 10/10 OK" (full blue bar), "Rendimiento p95: <= 236ms" (shorter blue bar). 
Clean, no grid lines, no 3D, no shadows. Blue bars (#2563EB) on white background. Spanish labels.
```

---

## 5. Justificación (estudio externo)

```
Minimalist illustration: a simple scale/balance icon on white background. 
Left side: "Un solo motor" with a single database cylinder icon. 
Right side: "Tres motores especializados" with three small database icons (relational, document, graph). 
The right side is slightly heavier (tipping down), indicating it's the better choice. 
Clean, monochrome with blue accent on the right side. No text except the two labels. Professional infographic style.
```

---

## 6. QR del repositorio

```
A clean, minimal QR code on a white background, black and white, high contrast, square format. 
No decoration, no logo inside. Below: small gray text "Escanear para ver el repositorio".
```

Para generar el QR real, usa: https://github.com/EmilioJaras3/residencias

---

## Notas

- **Estilo minimalista:** fondo blanco, texto negro, un solo acento azul (#2563EB). Sin sombras, sin glassmorphism, sin gradientes.
- **No repetir texto:** si la imagen ya explica algo, no duplicar con texto en el póster.
- **Gráficas con etiquetas:** cada punto/barra debe tener su etiqueta clara (qué significa).
- **Resultados de pruebas:** telegrafiados (concisos).
- **Metodología:** describir qué se hizo (proceso, no comandos).
- **Justificación:** citar fuentes reales [6]-[10] (Fowler, Richardson, Kleppmann, Newman).
- Copia cada prompt en Midjourney, DALL-E 3, Stable Diffusion, Leonardo.ai, Bing Image Creator, etc.
- Para el QR, usa un generador gratuito como qr-code-generator.com.
- Si tienes saldo en OpenCode o API key de fal.ai, puedo generar las imágenes automáticamente.
