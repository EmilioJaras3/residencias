# PROMPT PARA CLAUDE — Generación del póster académico (PPTX editable)

## Tu tarea

Genera un póster académico en formato **PPTX editable** a partir de la plantilla `Plantilla póster.pptx` que te adjunto. Usa el contenido y las instrucciones de este documento. NO generes una imagen y la pegues; todo el texto debe quedar en cuadros de texto editables de PowerPoint.

## Cómo hacerlo (metodología)

1. **Lee la plantilla** `Plantilla póster.pptx`. Identifica cada cuadro de texto placeholder y su posición.
2. **Reemplaza el texto** de cada placeholder por el contenido correspondiente de la sección "Contenido por sección" de este documento.
3. **Selecciona imágenes** de las que te proporciono. Elige la mejor para cada sección sin repetir información. Si una imagen ya explica algo, no dupliques con texto.
4. **Inserta el QR** (`qr_repositorio.png`) en el espacio del QR.
5. **Guarda** como `RedResidencias_UPCH_Poster.pptx`.

## Reglas del profesor (OBLIGATORIAS)

- **Planteamiento del problema:** representar con imagen/diagrama. Si la imagen ya explica, NO repetir con texto.
- **Decisiones tecnológicas:** mantener (son importantes).
- **Gráficas:** incluir diagramas de arquitectura, flujos y resultados (barras, diagramas), no solo iconos.
- **Resultados:** cuantificados + gráficas. Usar prosa narrativa, no estilo telegráfico.
- **Resultados de pruebas:** en prosa narrativa. Describir que se probo, que se encontro y que significa. Puede incluir viñetas pero con explicacion, no solo numeros sueltos.
- **Metodologia:** describir que se hizo para obtener los resultados (proceso, no comandos ni codigo). Mayor prosa/narrativa, contar la historia del desarrollo.
- **Justificación:** usar referencias externas (Fowler, Richardson, Kleppmann, Newman) que justifiquen el proyecto.
- **No repetir información** entre secciones. Si una imagen ya explica algo, no duplicar.
- **Diagrama de flujo de expedientes:** incluir cómo fluyen reportes y evaluaciones en MongoDB.
- **Explicar cómo se integró y decidió qué va en cada motor.**
- **Indicar qué significa cada punto en las gráficas** (etiquetar ejes, leyendas, puntos).
- **Tablas de resultados de pruebas** (no solo viñetas).
- **No poner nada que no se pueda explicar.**
- **Nombres justificados a la izquierda.**

## Datos del equipo

- Integrantes: Luis Emilio Jaras Sánchez, Antonio de Dejoyos Hernández (justificados a la izquierda)
- Docente: [Nombre completo del docente]
- Programa: Ingeniería en TI e Innovación Digital
- Institución: Universidad Politécnica de Chiapas
- Ciudad, Estado, País: Comitán de Domínguez, Chiapas, México

## Título (propio, refleja la contribución, no solo tecnologías)

"RedResidencias como caso de estudio: integración transaccional de bases de datos heterogéneas para la gestión de residencias profesionales"

## Contenido por sección (datos clave para que generes el texto)

### Resumen
Integración de PostgreSQL (identidad, catálogo, estado), MongoDB (expedientes y rúbricas versionadas) y Neo4j (competencias y contactos) mediante outbox transaccional con diff y reconcile. 56 pruebas contra motores reales. Concurrencia por último cupo. Falla parcial simulada y reparada. p95 ≤236 ms.

### Introducción
Aplicaciones académicas concentran datos en un solo motor relacional, limitando contenido semiestructurado y relaciones complejas. Sistemas multi-base (polystore): cada motor para lo que mejor resuelve. Referencias: PostgreSQL, MongoDB, Neo4j, FastAPI, Vue 3, reglas RD-01 a RD-14.

### Planteamiento del problema
4 dificultades: sin fuente única de verdad; expedientes y rúbricas que no encajan en relacional rígido; competencias y rutas de contacto que exigen recorridos de grafo; sin control de cupo concurrente ni trazabilidad de fallos parciales. Usuarios: estudiantes, asesores, coordinación. Representar con imagen/diagrama.

### Justificación
Pertinente por 4 dimensiones: tecnológica (3 paradigmas + outbox probado), operativa (cupos concurrentes, expedientes versionados), académica (proyecto integrador), social (trazabilidad). Fuentes externas: Fowler (Polyglot Persistence, 2011), Richardson (Transactional Outbox), Kleppmann (Designing Data-Intensive Applications, 2017), Richardson (Microservices Patterns, 2018), Newman (Building Microservices, 2021).

### Metodología
7 etapas: 1) Modelado (identidad tipada, 3 modelos, RD-01 a RD-14). 2) Arquitectura (capas, outbox, stack FastAPI/Vue/PG/Mongo/Neo4j). 3) Bases (DDL, $jsonSchema, restricción Neo4j, semilla UUIDs compartidos, bootstrap idempotente). 4) Primitiva transaccional (bloqueo de proyecto, validación estudiante activo/proyecto abierto/asignación única/cupo, errores RR001-RR004). 5) Backend (repos, servicios, routers, Argon2id, sesiones, CSRF, RBAC, outbox). 6) Frontend (Vue 3, 3D, scrollytelling, glassmorphism). 7) Pruebas (56 casos, catálogos, falla parcial, rendimiento).

Decisiones: PostgreSQL (transaccional), MongoDB (semiestructurado), Neo4j (grafos), FastAPI (OpenAPI), Vue 3 (ecosistema).

### Resultados
Funcionalidades: CRUD por motor, flujos integrados, outbox diff/run/reconcile, auth RBAC, recomendación por competencias (G-01: Monitoreo 2 > Cartografía 1), ruta de contacto (Mateo->Ana->Andina, 2 saltos).

Pruebas: 56 de 56 casos aprobados contra motores reales. Concurrencia: una sola asignacion exitosa y un rechazo RR001. Falla parcial: diff detecta la arista faltante, reconcile repara, diff limpio. Catalogo directo 19/19 OK, contra API 10/10 OK. Rendimiento p95 <= 236 ms.

Aportes: primitiva transaccional con cupo concurrente, identidad tipada compartida, outbox con reparación automática, UI por rol.

Valoración: objetivos F0-F7 cumplidos. Limitaciones: UI básica, backend sincrónico, sin paginación, CI/CD solo configurado, cookies Secure solo en producción.

Incluir gráficas (barras, diagrama de arquitectura, flujo de outbox). Indicar qué significa cada punto. Tabla de resultados de pruebas.

### Referencias
[1] PostgreSQL docs. [2] MongoDB manual. [3] Neo4j docs. [4] FastAPI. [5] Vue 3. [6] Fowler, Polyglot Persistence. [7] Richardson, Transactional Outbox. [8] Kleppmann, Designing Data-Intensive Applications. [9] Richardson, Microservices Patterns. [10] Newman, Building Microservices.

### QR del repositorio
Insertar el QR adjunto (qr_repositorio.png) con el enlace https://github.com/EmilioJaras3/residencias

## Datos de las imágenes adjuntas

Te adjunto varias imágenes explicativas. Selecciona la más adecuada para cada sección. NO uses todas si son redundantes. Elige las que mejor representen el contenido sin repetir información. Si una imagen ya explica algo, no dupliques con texto.

## Nota para Claude

Este documento contiene las instrucciones de cómo hacer el póster y los datos clave del proyecto. Genera el texto narrativo tú mismo basándote en estos datos. Prioriza prosa sobre viñetas. Usa gráficas donde se indique. No pongas nada que no se pueda explicar oralmente. Nombres justificados a la izquierda.

Si algún texto es muy largo para el espacio disponible, resume sin perder los datos clave (números, nombres, resultados). Prioriza: título, resumen, resultados y evidencias.
