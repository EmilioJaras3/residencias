# PROMPT FINAL PARA CLAUDE — Generación del póster académico (PPTX editable)

## Instrucción principal

Eres un asistente que va a generar un póster académico en formato **PPTX editable** a partir de la plantilla `Plantilla póster.pptx` que te adjunto.

**Reglas obligatorias:**
1. Usa la plantilla PPTX adjunta como base. NO generes una imagen y la pegues. Todo el texto debe quedar en cuadros de texto editables de PowerPoint.
2. Respeta la estructura y el diseño de la plantilla (colores, fuentes, tamaños, posiciones de los recuadros). Solo reemplaza el texto placeholder por el contenido de este documento.
3. No inventes datos: todo el contenido debe derivarse de la información proporcionada aquí, que proviene de los entregables y evidencias del proyecto.
4. El título debe ser propio y reflejar la contribución del proyecto, no solo listar tecnologías.
5. Incluye el código QR adjunto (`qr_repositorio.png`) en el espacio destinado al QR, con el enlace https://github.com/EmilioJaras3/residencias
6. Guarda el archivo como `RedResidencias_UPCH_Poster.pptx`.

## Instrucciones del profesor (OBLIGATORIAS)

1. **Planteamiento del problema:** representarlo con una imagen/diagrama. Si la imagen ya explica lo que quieres decir, NO repetir con texto. La imagen debe ser explicativa, no solo iconos.
2. **Decisiones tecnológicas:** sí, mantenerlas (son importantes para la justificación).
3. **Gráficas:** incluir diagramas de arquitectura, flujos y resultados. En Resultados poner gráficas de los resultados (barras, diagramas), no solo iconos.
4. **Resultados:** incluir resultados cuantificados acompañados de gráficas. Mayor prosa/narrativa, no todo telegrafiado.
5. **Resultados de pruebas:** telegrafiados (concisos, en viñetas, sin texto largo). Ejemplo: "56/56 pruebas OK; concurrencia: 1 commit + 1 RR001; falla parcial: diff detecta, reconcile repara."
6. **Metodología:** describir qué se hizo para obtener los resultados (proceso, no comandos ni código).
7. **Justificación:** usar las referencias [6] a [10] (Fowler, Richardson, Kleppmann, Newman) que ya están en el documento.
8. **No repetir información** entre secciones. Si una imagen ya explica algo, no duplicar con texto.
9. **Diagrama de flujo de expedientes:** incluir un diagrama que muestre cómo fluyen los reportes y evaluaciones en el expediente (MongoDB).
10. **Cómo se integró y decidió qué va:** explicar el proceso de integración y las decisiones de qué información va en cada motor.
11. **P95:** incluir la métrica p95 en los resultados de rendimiento.
12. **Indicar qué significa cada punto en las gráficas:** etiquetar ejes, leyendas y puntos de datos.
13. **Tablas de resultados de pruebas:** incluir una tabla (no solo viñetas) con los resultados de pruebas.
14. **No poner nada que no se pueda explicar:** solo incluir lo que el equipo puede defender oralmente.
15. **Mayor prosa/narrativa:** usar párrafos narrativos en lugar de solo viñetas. El póster debe contar una historia.
16. **Nombres justificados a la izquierda:** alinear los nombres de los integrantes a la izquierda.

## Imágenes adjuntas

Te adjunto varias imágenes explicativas. Selecciona la más adecuada para cada sección. NO uses todas si son redundantes. Elige las que mejor representen el contenido sin repetir información.

Archivos adjuntos:
- `qr_repositorio.png` — QR del repositorio (OBLIGATORIO, insertar en el espacio del QR).
- Las imágenes que yo te proporciono (planteamiento, arquitectura, flujo, resultados, etc.) — selecciona las mejores para cada sección.

---

## Datos del equipo (completar)

- **Integrantes:** Luis Emilio Jaras Sánchez, Antonio de Dejoyos Hernández (justificados a la izquierda)
- **Docente:** [Nombre completo del docente]
- **Programa educativo:** Ingeniería en TI e Innovación Digital
- **Institución:** Universidad Politécnica de Chiapas
- **Ciudad, Estado, País:** Comitán de Domínguez, Chiapas, México

---

## Título del trabajo (propio, refleja la contribución)

**"RedResidencias como caso de estudio: integración transaccional de bases de datos heterogéneas para la gestión de residencias profesionales"**

---

## Resumen

¿Cómo mantener coherentes la identidad, los expedientes y las redes de contacto cuando residen en tres motores distintos? RedResidencias integra PostgreSQL (identidad, catálogo y estado), MongoDB (expedientes y rúbricas versionadas) y Neo4j (competencias y contactos) mediante un outbox transaccional con reintentos, diff y reconciliación. Con 56 pruebas contra motores reales, el catálogo valida 19/19 de forma directa y 10/10 contra la API; la recomendación responde con p95 ≤236 ms y, tras detener Neo4j, reconcile restituye un diff limpio. Persisten limitaciones de interfaz, escalabilidad y CI/CD.

---

## Introducción

La gestión de residencias combina estado de asignación, expedientes semiestructurados y redes de contacto: perfiles que un solo motor relacional atiende con dificultad. La literatura sobre sistemas multi-base (polystore) propone asignar a cada motor lo que mejor resuelve: relacional para el estado transaccional, documental para contenido flexible y grafos para relaciones. Con apoyo en la documentación de PostgreSQL, MongoDB, Neo4j y FastAPI [1]-[5] y en las reglas de dominio RD-01 a RD-14, el objetivo es integrar los tres motores con una fuente única de verdad.

---

## Planteamiento del problema

Estudiantes, asesores y coordinación asignan proyectos con cupo limitado y gestionan expedientes y contactos. Sin integración resultan asignaciones inconsistentes y expedientes dispersos. Se detectaron cuatro dificultades:

- Sin fuente única de verdad para identidad y estado de asignación.
- Expedientes y rúbricas versionadas que no encajan en un esquema relacional rígido.
- Competencias y rutas de contacto que exigen recorridos de grafo, no SQL.
- Sin control de cupo concurrente ni trazabilidad de fallos parciales.

¿Cómo integrar tres motores sin perder coherencia de identificadores ni trazabilidad ante fallos parciales?

Representar este planteamiento con una imagen/diagrama. Si la imagen ya explica la situación, no repetir con texto.

---

## Justificación

La solución es pertinente porque:

- **Tecnológica:** demuestra integración real de tres paradigmas de datos (relacional, documental, grafo) con un patrón de consistencia eventual (outbox) probado con falla parcial.
- **Operativa:** centraliza la gestión de residencias, controla cupos concurrentemente y mantiene expedientes versionados.
- **Académica:** constituye un proyecto integrador que ejercita modelado multi-base, transacciones, autenticación, API REST, UI y pruebas automatizadas.
- **Social:** mejora la trazabilidad de las residencias profesionales y el servicio social, beneficiando a estudiantes y empresas receptoras.

La pertinencia tecnológica se sustenta en el principio de persistencia políglota [6], que establece que cada motor debe usarse para lo que mejor resuelve. La consistencia eventual se logra mediante el patrón de outbox transaccional [7], documentado en [8][9]. La arquitectura por capas sigue las recomendaciones de [10].

---

## Metodología

Proceso de diseño, desarrollo e integración:

1. **Modelado (F2):** modelo común con identidad tipada; modelos relacional, documental y de grafo; diccionario de datos y reglas de dominio RD-01 a RD-14.
2. **Arquitectura (F3):** capas (UI -> API -> servicios -> repositorios -> motores), ownership por motor, outbox transaccional, contrato de estados por fuente. Stack: FastAPI, Vue 3, PostgreSQL, MongoDB, Neo4j.
3. **Bases (F4):** DDL con restricciones e índices; validadores $jsonSchema; restricción de identidad en Neo4j; semilla determinista con UUIDs compartidos; bootstrap idempotente y verificación cruzada.
4. **Primitiva transaccional:** creación de asignación que bloquea el proyecto para validar estudiante activo, proyecto abierto, asignación única y cupo disponible, con errores de dominio RR001 a RR004.
5. **Backend (F6):** repositorios por motor, servicios, routers REST, autenticación Argon2id, sesiones, CSRF, RBAC, outbox (list, run, diff, reconcile), health.
6. **Frontend (F6):** Vue 3 + TypeScript + Vite, vistas por rol, fondo 3D (Three.js), scrollytelling (GSAP ScrollTrigger), glassmorphism.
7. **Pruebas (F7):** 56 casos (base, API, E2E Playwright, unitarios), catálogos, simulación de falla parcial, rendimiento.

Decisiones tecnológicas: PostgreSQL como fuente de verdad por su soporte transaccional y restricciones; MongoDB para contenido semiestructurado y rúbricas versionadas; Neo4j para competencias y contactos; FastAPI por su integración con OpenAPI; Vue 3 por su ecosistema y TypeScript.

Incluir diagrama de flujo de expedientes (cómo fluyen los reportes y evaluaciones en MongoDB). Explicar cómo se integró y decidió qué va en cada motor.

---

## Resultados

Funcionalidades implementadas:
- CRUD por motor (estudiantes, asesores, empresas, proyectos, asignaciones, expedientes, rúbricas).
- Flujos integrados: crear asignación proyecta expediente en Mongo y arista OFRECE_PROYECTO en Neo4j.
- Outbox con diff, run y reconcile para reparar divergencias.
- Autenticación individual, sesiones, CSRF, RBAC.
- Recomendación de proyectos por competencias (G-01: Monitoreo antes que Cartografía para Mateo).
- Ruta de contacto dirigida (Mateo -> Ana -> Empresa Andina, 2 saltos).

Resultados de pruebas (telegrafiados):
- 56/56 pruebas OK.
- Concurrencia: 1 commit + 1 rechazo RR001.
- Falla parcial: diff detecta arista faltante, reconcile repara, diff limpio.
- Catálogo directo: 19/19 OK. Catálogo contra API: 10/10 OK.
- Rendimiento: p95 <= 236 ms (recomendación), <= 189 ms (diff).

Aportes principales:
- Primitiva transaccional de asignación con control de cupo concurrente.
- Modelo de identidad tipada compartido entre tres motores.
- Outbox transaccional con detección y reparación automática de divergencias.
- Interfaz web funcional por rol con fondo 3D y scrollytelling.

Valoración: se cumplieron los objetivos de F0 a F7. Limitaciones identificadas: UI básica (sin validación avanzada ni tests E2E de flujos complejos), backend sincrónico (no escalable), sin paginación en la UI, CI/CD solo configurado, cookies Secure solo en producción (configurable).

Incluir gráficas de resultados (barras de tiempos, diagrama de arquitectura, flujo de outbox). Indicar qué significa cada punto en las gráficas.

---

## Referencias

[1] PostgreSQL Global Development Group, "PostgreSQL documentation." [Online]. Available: https://www.postgresql.org/docs/. [Accessed: Nov. 2026].

[2] MongoDB, Inc., "MongoDB manual." [Online]. Available: https://www.mongodb.com/docs/manual/. [Accessed: Nov. 2026].

[3] Neo4j, Inc., "Neo4j documentation." [Online]. Available: https://neo4j.com/docs/. [Accessed: Nov. 2026].

[4] FastAPI, "FastAPI documentation." [Online]. Available: https://fastapi.tiangolo.com/. [Accessed: Nov. 2026].

[5] Vue.js, "Vue 3 documentation." [Online]. Available: https://vuejs.org/guide/. [Accessed: Nov. 2026].

[6] M. Fowler, "Polyglot Persistence", martinfowler.com, 2011. https://martinfowler.com/bliki/PolyglotPersistence.html

[7] C. Richardson, "Transactional Outbox Pattern", microservices.io. https://microservices.io/patterns/data/transactional-outbox.html

[8] M. Kleppmann, "Designing Data-Intensive Applications", O'Reilly, 2017, ISBN 978-1449373320.

[9] C. Richardson, "Microservices Patterns", Manning, 2018, ISBN 978-1617294549.

[10] S. Newman, "Building Microservices", 2nd ed., O'Reilly, 2021, ISBN 978-1492033531.

---

## QR del repositorio

[Insertar aquí el código QR con el enlace al repositorio del proyecto]

El código QR está en el archivo adjunto: `qr_repositorio.png`
Enlace: https://github.com/EmilioJaras3/residencias

(El usuario debe insertar el QR en la plantilla PPTX en el espacio destinado.)

---

## Nota para Claude

Este documento contiene todo el contenido organizado por sección de la plantilla del póster.

Tu tarea es tomar la plantilla `Plantilla póster.pptx` adjunta y reemplazar el texto placeholder de cada recuadro por el contenido correspondiente de este documento, manteniendo el diseño, fuentes, colores y posiciones de la plantilla.

**NO generes una imagen y la pegues.** El resultado debe ser un PPTX editable donde cada sección sea un cuadro de texto editable.

**Instrucciones del profesor (OBLIGATORIAS):**
- Planteamiento del problema: representarlo con una imagen/diagrama. Si la imagen ya explica lo que quieres decir, NO repetir con texto. La imagen debe ser explicativa, no solo iconos.
- Decisiones tecnológicas: sí, mantenerlas.
- Gráficas: incluir diagramas de arquitectura, flujos y resultados (barras, diagramas), no solo iconos.
- Resultados: incluir resultados cuantificados con gráficas. Mayor prosa/narrativa.
- Resultados de pruebas: telegrafiados (concisos, en viñetas, sin texto largo).
- Metodología: describir qué se hizo para obtener los resultados (proceso, no comandos ni código).
- Justificación: usar las referencias [6] a [10] (Fowler, Richardson, Kleppmann, Newman) que ya están en el documento.
- No repetir información entre secciones. Si una imagen ya explica algo, no duplicar con texto.
- Incluir diagrama de flujo de expedientes (cómo fluyen los reportes y evaluaciones en MongoDB).
- Explicar cómo se integró y decidió qué va en cada motor.
- Indicar qué significa cada punto en las gráficas (etiquetar ejes, leyendas, puntos).
- Incluir tablas de resultados de pruebas (no solo viñetas).
- No poner nada que no se pueda explicar.
- Nombres justificados a la izquierda.

Si algún texto es muy largo para el espacio disponible, resume sin perder los datos clave (números, nombres, resultados). Prioriza: título, resumen, resultados y evidencias.

**Imágenes adjuntas:** Selecciona las más adecuadas para cada sección de las imágenes que te proporciono. NO uses todas si son redundantes. Elige las que mejor representen el contenido sin repetir información.
