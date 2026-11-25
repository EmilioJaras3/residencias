# PROMPT PARA CLAUDE — Generación del póster académico (PPTX editable)

## Instrucción principal

Eres un asistente que va a generar un póster académico en formato **PPTX editable** a partir de la plantilla `Plantilla póster.pptx` que te adjunto.

**Reglas obligatorias:**
1. Usa la plantilla PPTX adjunta como base. NO generes una imagen y la pegues. Todo el texto debe quedar en cuadros de texto editables de PowerPoint.
2. Respeta la estructura y el diseño de la plantilla (colores, fuentes, tamaños, posiciones de los recuadros). Solo reemplaza el texto placeholder por el contenido de este documento.
3. No inventes datos: todo el contenido debe derivarse de la información proporcionada aquí, que proviene de los entregables y evidencias del proyecto.
4. El título debe ser propio y reflejar la contribución del proyecto, no solo listar tecnologías.
5. Incluye un código QR con el enlace al repositorio (genera el QR como imagen insertada, o deja un placeholder claro para que el usuario lo inserte).
6. Guarda el archivo como `RedResidencias_UPCH_Poster.pptx`.

---

## Datos del equipo (completar)

- **Integrantes:** [Nombre completo 1], [Nombre completo 2], [Nombre completo 3]
- **Docente:** [Nombre completo del docente]
- **Programa educativo:** [Tu programa, ej. Ingeniería en Sistemas Computacionales]
- **Institución:** [Tu universidad]
- **Ciudad, Estado, País:** [Ciudad], [Estado], México

---

## Título del trabajo (propio, refleja la contribución)

**"Integración transaccional de bases de datos heterogéneas para la gestión de residencias profesionales: una aplicación con PostgreSQL, MongoDB y Neo4j"**

(Alternativa más corta: "Coherencia multi-base con outbox transaccional para gestión de residencias profesionales")

---

## Resumen (síntesis del problema, objetivo, metodología y resultados)

Se desarrolló una aplicación web que integra tres bases de datos heterogéneas (PostgreSQL, MongoDB y Neo4j) para la gestión de residencias profesionales y servicio social. PostgreSQL actúa como fuente de verdad de identidad, catálogo y estado; MongoDB almacena expedientes y rúbricas versionadas; Neo4j modela competencias y redes de contacto. La integración se realiza mediante un outbox transaccional que proyecta cambios con reintentos, detección de divergencias (diff) y reconciliación automática. Se implementó autenticación individual con sesiones, CSRF y RBAC para tres roles (Estudiante, Coordinación, Asesor), una interfaz Vue 3, y 56 pruebas automatizadas contra motores reales, incluyendo concurrencia por el último cupo y simulación de falla parcial. El sistema demuestra coherencia de identificadores entre los tres motores y recuperación automática ante caídas de un motor derivado.

---

## Introducción (contexto general y antecedentes)

Las aplicaciones académicas suelen concentrar todos los datos en un solo motor relacional, lo que limita la representación de contenido semiestructurado (expedientes) y de relaciones complejas (redes de contacto). La literatura sobre sistemas multi-base (polystore) establece que cada motor debe usarse para lo que mejor resuelve: relacional para estado transaccional, documental para contenido flexible, grafos para relaciones. Este proyecto aplica ese principio a la gestión de residencias profesionales, donde coexisten datos de identidad, expedientes de reportes/evaluaciones y redes de contacto entre estudiantes, egresados y empresas. Se tomaron como referencia la documentación oficial de PostgreSQL, MongoDB, Neo4j y FastAPI, así como los modelos de datos y reglas de dominio documentados en el proyecto (RD-01 a RD-14).

---

## Planteamiento del problema

La gestión de residencias profesionales implica coordinar estudiantes, asesores académicos y empresariales, empresas receptoras, proyectos con cupo limitado y expedientes de reportes y evaluaciones. Las dificultades detectadas fueron:

- No existía una fuente única de verdad para la identidad y el estado de asignación.
- Los expedientes (reportes mensuales, evaluaciones con rúbricas versionadas) no encajaban bien en un esquema relacional rígido.
- La búsqueda de proyectos compatibles por competencias y la ruta de contacto entre estudiantes y empresas requerían recorridos de grafo, no SQL.
- No había control de cupo concurrente ni trazabilidad de fallos parciales entre motores.

Usuarios involucrados: estudiantes, asesores (académicos y empresariales) y coordinación. Consecuencia principal: asignaciones inconsistentes, expedientes dispersos y sin trazabilidad.

---

## Justificación

La solución es pertinente porque:

- **Tecnológica:** demuestra integración real de tres paradigmas de datos (relacional, documental, grafo) con un patrón de consistencia eventual (outbox) probado con falla parcial.
- **Operativa:** centraliza la gestión de residencias, controla cupos concurrentemente y mantiene expedientes versionados.
- **Académica:** constituye un proyecto integrador que ejercita modelado multi-base, transacciones, autenticación, API REST, UI y pruebas automatizadas.
- **Social:** mejora la trazabilidad de las residencias profesionales y el servicio social, beneficiando a estudiantes y empresas receptoras.

Frente a la situación identificada, aporta una fuente única de verdad con proyecciones derivadas reparables, en lugar de datos duplicados e inconsistentes.

---

## Metodología

**Nota de estilo:** No usar lenguaje de comandos o código en el póster. En lugar de "fn_crear_asignacion bloquea el proyecto (FOR UPDATE)", escribir: "La creación de una asignación bloquea el proyecto para validar estudiante activo, proyecto abierto, asignación única y cupo disponible, con errores de dominio RR001 a RR004."

Proceso de diseño, desarrollo e integración:

1. **Modelado (F2):** modelo común con identidad tipada; modelos relacional, documental y de grafo; diccionario de datos y reglas de dominio RD-01 a RD-14.
2. **Arquitectura (F3):** capas (UI -> API -> servicios -> repositorios -> motores), ownership por motor, outbox transaccional, contrato de estados por fuente. Stack: FastAPI, Vue 3, PostgreSQL, MongoDB, Neo4j.
3. **Bases (F4):** DDL con restricciones e índices; validadores $jsonSchema; restricción de identidad en Neo4j; semilla determinista con UUIDs compartidos; bootstrap idempotente (scripts/bootstrap.py) y verificación cruzada (scripts/check_consistency.py).
4. **Primitiva transaccional:** funcion de creacion de asignacion que bloquea el proyecto, valida estudiante activo, proyecto abierto, asignacion unica y cupo disponible, con errores de dominio RR001 a RR004.
5. **Backend (F6):** repositorios por motor, servicios, routers REST, autenticación Argon2id, sesiones, CSRF, RBAC, outbox (list, run, diff, reconcile), health.
6. **Frontend (F6):** Vue 3 + TypeScript + Vite, vistas por rol, fondo 3D (Three.js), scrollytelling (GSAP ScrollTrigger), glassmorphism.
7. **Pruebas (F7):** 56 casos (base, API, E2E Playwright, unitarios), catálogos, simulación de falla parcial, rendimiento.

Decisiones tecnológicas: PostgreSQL como fuente de verdad por su soporte transaccional y restricciones; MongoDB para contenido semiestructurado y rúbricas versionadas; Neo4j para competencias y contactos; FastAPI por su integración con OpenAPI; Vue 3 por su ecosistema y TypeScript.

---

## Resultados

Funcionalidades implementadas:
- CRUD por motor (estudiantes, asesores, empresas, proyectos, asignaciones, expedientes, rúbricas).
- Flujos integrados: crear asignación proyecta expediente en Mongo y arista OFRECE_PROYECTO en Neo4j.
- Outbox con diff, run y reconcile para reparar divergencias.
- Autenticación individual, sesiones, CSRF, RBAC.
- Recomendación de proyectos por competencias (G-01: Monitoreo antes que Cartografía para Mateo).
- Ruta de contacto dirigida (Mateo -> Ana -> Empresa Andina, 2 saltos).

Evidencias de funcionamiento:
- Bootstrap idempotente: 2 ejecuciones consecutivas con conteos idénticos (19 identidades, 2 asignaciones, 2 expedientes, 2 catálogos, 12 nodos, 17 relaciones).
- check_consistency.py: OK (identificadores y proyecciones coherentes).
- 56 pruebas pasan (46 de base/API + 4 E2E + 6 unitarias).
- Catálogo directo: 19/19 OK. Catálogo contra la API: 10/10 OK.
- Falla parcial: Neo4j detenido -> diff reporta arista faltante -> reinicio -> reconcile repara -> diff limpio.
- Rendimiento: p95 <= 236 ms (recomendación), <= 189 ms (diff).

Aportaciones principales:
- Primitiva transaccional de asignación con control de cupo concurrente.
- Modelo de identidad tipada compartido entre tres motores.
- Outbox transaccional con detección y reparación automática de divergencias.
- Interfaz web funcional por rol con fondo 3D y scrollytelling.

Valoración: se cumplieron los objetivos de F0 a F7. Limitaciones identificadas: UI básica (sin validación avanzada ni tests E2E de flujos complejos), backend sincrónico (no escalable), sin paginación en la UI, sin CI/CD ejecutado (solo configurado), cookies Secure solo en producción (configurable).

---

## Referencias

[1] PostgreSQL Global Development Group, "PostgreSQL documentation." [Online]. Available: https://www.postgresql.org/docs/. [Accessed: Nov. 2026].

[2] MongoDB, Inc., "MongoDB manual." [Online]. Available: https://www.mongodb.com/docs/manual/. [Accessed: Nov. 2026].

[3] Neo4j, Inc., "Neo4j documentation." [Online]. Available: https://neo4j.com/docs/. [Accessed: Nov. 2026].

[4] FastAPI, "FastAPI documentation." [Online]. Available: https://fastapi.tiangolo.com/. [Accessed: Nov. 2026].

[5] Vue.js, "Vue 3 documentation." [Online]. Available: https://vuejs.org/guide/. [Accessed: Nov. 2026].

[6] Three.js, "Three.js documentation." [Online]. Available: https://threejs.org/docs/. [Accessed: Nov. 2026].

[7] GSAP, "GSAP documentation." [Online]. Available: https://gsap.com/docs/. [Accessed: Nov. 2026].

[8] R. Elmasri and S. B. Navathe, "Fundamentals of Database Systems", 7th ed., Pearson, 2016.

[9] E. F. Codd, "A relational model of data for large shared data banks", Communications of the ACM, vol. 13, no. 6, pp. 377-387, 1970.

[10] Documentación del proyecto: docs/modelos/, docs/arquitectura.md, docs/decisiones-tecnologicas.md, docs/estado.md.

---

[6] M. Fowler, "Polyglot Persistence", martinfowler.com, 2011. https://martinfowler.com/bliki/PolyglotPersistence.html
[7] C. Richardson, "Transactional Outbox Pattern", microservices.io. https://microservices.io/patterns/data/transactional-outbox.html
[8] M. Kleppmann, "Designing Data-Intensive Applications", O'Reilly, 2017, ISBN 978-1449373320.
[9] C. Richardson, "Microservices Patterns", Manning, 2018, ISBN 978-1617294549.
[10] S. Newman, "Building Microservices", 2nd ed., O'Reilly, 2021, ISBN 978-1492033531.

## QR del repositorio

[Insertar aquí el código QR con el enlace al repositorio del proyecto]

(El usuario debe generar el QR apuntando a la URL de su repositorio y pegarlo en la plantilla PPTX en el espacio destinado.)

---

## Nota para Claude

Este documento contiene todo el contenido organizado por sección de la plantilla del póster. 
Tu tarea es tomar la plantilla `Plantilla póster.pptx` adjunta y reemplazar el texto placeholder de cada recuadro por el contenido correspondiente de este documento, manteniendo el diseño, fuentes, colores y posiciones de la plantilla. 

**NO generes una imagen y la pegues.** El resultado debe ser un PPTX editable donde cada sección sea un cuadro de texto editable.


La pertinencia tecnologica se sustenta en el principio de persistencia poliglota [6], que establece que cada motor debe usarse para lo que mejor resuelve: relacional para estado transaccional, documental para contenido flexible y grafos para relaciones. La consistencia eventual entre motores se logra mediante el patron de outbox transaccional [7], cuya efectividad ha sido documentada en sistemas distribuidos [8][9]. La arquitectura por capas sigue las recomendaciones de [10].

Si algún texto es muy largo para el espacio disponible, resume sin perder los datos clave (números, nombres, resultados). Prioriza: título, resumen, resultados y evidencias.


---

## Instrucciones del profesor (OBLIGATORIAS para el diseno del poster)

1. **Planteamiento del problema:** puede representarse con una imagen/diagrama. No repetir informacion textual. Usar una figura que resuma la situacion problematica.
2. **Decisiones tecnologicas:** si mantenerlas (son importantes para la justificacion).
3. **Graficas:** incluir diagramas de arquitectura, flujos y resultados.
4. **Resultados:** incluir resultados cuantificados.
5. **Resultados de pruebas:** telegrafiados (concisos, en viñetas, sin texto largo). Ejemplo: "56/56 pruebas OK; concurrencia: 1 commit + 1 RR001; falla parcial: diff detecta, reconcile repara."
6. **Metodologia:** describir que se hizo (proceso, no comandos). No usar lenguaje de comandos ni codigo. En lugar de "fn_crear_asignacion bloquea el proyecto (FOR UPDATE)", escribir: "La creacion de una asignacion bloquea el proyecto para validar estudiante activo, proyecto abierto, asignacion unica y cupo disponible, con errores de dominio RR001 a RR004."
7. **Justificacion:** buscar informacion externa o un estudio que justifique el proyecto y la metodologia. Usar las referencias [6] a [10] proporcionadas (Fowler, Richardson, Kleppmann, Newman).
8. **No repetir informacion** entre secciones.
