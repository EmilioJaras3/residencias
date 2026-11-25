# Propuesta de aplicación: RedResidencias UPCH

RedResidencias UPCH propone apoyar la gestión de residencias profesionales y servicio social, desde la asignación hasta el seguimiento y la consulta de información. La propuesta distribuye responsabilidades entre PostgreSQL, MongoDB y Neo4j porque cada motor aporta una capacidad distinta; no plantea mantener tres copias completas de los mismos datos. Los casos de esta ficha son ejemplos sintéticos de comportamiento esperado, no resultados observados ni pruebas ejecutadas.

## 1. Nombre

**RedResidencias UPCH**: aplicación de apoyo a la gestión de residencias profesionales y servicio social de la Universidad Politécnica de Chiapas.

## 2. Problema

La propuesta parte de un escenario de trabajo por validar —no de una afirmación sobre una práctica institucional comprobada—: la información de plazas, expedientes y relaciones podría recibirse en hojas de cálculo separadas y correos. Esa fragmentación hipotética dificulta reunir el contexto necesario para coordinar una asignación, revisar reportes y evaluaciones, o explorar vínculos pertinentes.

En ese escenario, una asignación necesita reglas consistentes de cupo y estado; un expediente reúne reportes y evaluaciones que pueden variar por empresa y carrera; y una recomendación de proyecto o de contacto depende de competencias y relaciones. La propuesta reúne esas consultas detrás de una aplicación, con una fuente oficial de identidad y estado, un dueño para el contenido flexible del expediente y otro para las relaciones del grafo.

## 3. Usuarios

- **Estudiante:** consulta su asignación, expediente, reportes y recomendaciones pertinentes.
- **Coordinación de residencias y servicio social:** gestiona plazas, asignaciones y seguimiento, y consulta información consolidada para atender casos.
- **Asesor académico o asesor de empresa:** registra y consulta reportes de seguimiento y evaluaciones dentro de la responsabilidad que le corresponda.

Los egresados pueden aparecer como entidades de contacto en una recomendación, pero no se los define como usuarios del sistema. Los permisos y flujos detallados quedan para una etapa de diseño posterior; esta ficha no define autenticación ni una interfaz HTTP.

## 4. Objetivo

Permitir que la coordinación gestione las asignaciones de residencias y servicio social sin exceder el cupo, con un máximo de una asignación activa por estudiante. Los estudiantes podrán consultar su asignación y recibir recomendaciones de proyectos por competencias y rutas de contacto justificadas; los asesores podrán registrar y consultar reportes mensuales y evaluaciones en el expediente. El resultado futuro será demostrable mediante los cuatro casos sintéticos de §6 y operaciones de creación, consulta, modificación y eliminación (CRUD) en las responsabilidades propias de los tres motores. Esta propuesta no autoriza F2 ni fija esquemas definitivos.

## 5. Alcance

El dominio propuesto comprende residencias profesionales y servicio social: plazas y asignaciones; expedientes con reportes y evaluaciones variables; y relaciones de competencias, egresados y empresas que permitan orientar contactos. La integración presentará una vista del estudiante sin convertirla en una copia completa de las tres bases.

**Incluido en el objetivo funcional futuro:** una aplicación coordinada por Python/FastAPI, operaciones CRUD demostrables en cada motor y datos sintéticos reproducibles. La interfaz debe servir a los usuarios definidos y permitir consultar, modificar o eliminar los datos y servicios requeridos por el alcance evaluable.

**Exclusiones del proyecto:** OAuth avanzado, microservicios, transacciones distribuidas, servicios en la nube, Kafka, Debezium y motores de base de datos adicionales. No forman parte del problema propuesto ni se incorporan por conveniencia técnica.

**Fuera de F1 (límite de fase, no exclusión del objetivo futuro):** implementación de código, interfaz gráfica separada, modelos o diccionarios definitivos, tablas, colecciones o etiquetas finales, contratos de sincronización, carga de datos, pruebas de motores y cambios al entorno de F0. En fases de implementación, solo los repositorios de la aplicación hablarán con las bases; clientes y demostraciones no se conectarán directamente a ellas, salvo los scripts autorizados de carga y prueba de base. Ningún motor será un espejo completo de los otros.

**Interfaz pendiente de aceptación:** la guía §§7.7–8 solicita una interfaz funcional para los usuarios definidos. `/docs` interactivo junto con una colección reproducible de peticiones es una propuesta de demostración del encargo, no una excepción de rúbrica aprobada. La equivalencia debe confirmarse expresamente; no se da por satisfecha en esta ficha y no se construye una interfaz separada en F1.

## 6. Operaciones

Las siguientes cuatro situaciones son **casos sintéticos**. Cada resultado es esperado y sirve para delimitar el comportamiento futuro; no describe una ejecución real.

### Caso R-01 — Última plaza para dos estudiantes

- **Entrada:** una residencia tiene capacidad disponible de una plaza; dos estudiantes distintos, ambos elegibles, solicitan esa última plaza de manera concurrente.
- **Resultado esperado:** exactamente una solicitud termina como asignación confirmada y la otra no obtiene plaza por falta de cupo. No se elige de antemano un ganador: cualquiera puede ser el único éxito, pero nunca ambos.
- **Borde y regla de concurrencia:** la comprobación y reserva del cupo deben ser atómicas; para dos solicitudes elegibles concurrentes por la última plaza, exactamente una se confirma y no se predetermina cuál. Se rechaza toda segunda asignación activa para un mismo estudiante.
- **Escenario hipotético separado de rollback:** en una operación de un único escritor, sin otra solicitud concurrente que haya confirmado la plaza, si la escritura falla antes del `commit`, se ejecuta `rollback` explícito y esa operación deja el cupo disponible. Esta expectativa no se aplica a un caso donde otro escritor ya confirmó la asignación.

### Caso D-01 — Expediente con rúbrica variable

- **Entrada:** expediente sintético de **Lucía Ramos** en **Empresa Horizonte**, carrera **Ingeniería Ambiental**, con un reporte mensual anidado que contiene una evaluación. Se consideran dos variantes ilustrativas de rúbrica: (1) para Empresa Horizonte e Ingeniería Ambiental, pertinencia del método ambiental y seguridad de campo; (2) para **Empresa Andina** e **Ingeniería Industrial**, mejora de procesos y coordinación de equipo. Son ejemplos de criterios, no una estructura de datos final.
- **Resultado esperado:** el reporte y su evaluación se conservan dentro del expediente con el contexto de empresa y carrera que permite interpretar la variante aplicable, sin exigir campos idénticos para todas las rúbricas.
- **Borde y regla:** se prevé validar con JSON Schema la estructura del expediente y los campos requeridos por la variante aplicable. Una evaluación sin un criterio requerido se rechaza y no se guarda como completa. Un expediente sin reportes se distingue de uno cuya fuente documental no pudo consultarse.

### Caso G-01 — Proyectos compatibles y ruta de contacto

- **Entrada:** **Mateo Silva** declara las competencias **SIG** y **muestreo ambiental**. La pregunta de recomendación compara dos proyectos: **Monitoreo de cuencas**, que requiere SIG y muestreo ambiental, y **Cartografía de cobertura vegetal**, que requiere SIG y teledetección. Como pregunta separada, se busca una ruta dirigida de contacto desde Mateo hasta **Empresa Andina**; existe la secuencia **Mateo Silva → Ana Torres** (egresada) → **Empresa Andina**, y no existe una relación directa Mateo→Empresa Andina.
- **Resultado esperado:** la recomendación de proyectos coloca Monitoreo de cuencas antes que Cartografía de cobertura vegetal porque comparte dos competencias frente a una. Independientemente, la consulta de contacto informa la ruta dirigida más corta de dos relaciones estudiante→egresada→empresa. Son dos consultas distintas: el resultado de una no depende del de la otra.
- **Borde y regla:** si ningún proyecto comparte competencias, la pregunta de proyectos devuelve que no hay coincidencia; si no existe una ruta dirigida de contacto, esa pregunta devuelve que no hay camino. La ausencia de camino no suprime una recomendación de proyecto válida y la falta de coincidencia de proyecto no suprime una ruta de contacto. Ningún resultado se inventa y una fuente de grafo no disponible se distingue de una búsqueda sin resultados.

### Caso I-01 — Perfil integrado de estudiante

- **Entrada:** consulta lógica del perfil sintético de **Lucía Ramos**.
- **Resultado esperado:** una respuesta muestra su identidad y asignación activa a **Seguimiento de manantiales** desde PostgreSQL; el reporte de Empresa Horizonte desde MongoDB; y **Monitoreo de cuencas** como proyecto sugerido junto con **Mateo Silva** como compañero afín por compartir SIG, desde Neo4j. Es una consulta, no una segunda asignación. La vista identifica cada fuente y comunica su estado por separado.
- **Borde y regla:** si una fuente responde correctamente y confirma que no existe un dato, se presenta como **ausente confirmado**. Si no se pudo consultar esa fuente, se presenta como **no disponible**. No se interpreta un error como ausencia ni se reporta un perfil completo cuando alguna fuente está indisponible.

## 7. Datos necesarios

La propuesta requiere, conceptualmente, estos grupos de información; no constituye un modelo de datos final:

- **Asignación:** identidad institucional de referencia, residencia o servicio, elegibilidad, capacidad, estado y vigencia de la asignación.
- **Expediente:** reportes de seguimiento, evaluaciones, contexto de empresa y carrera, y rúbricas variables.
- **Relaciones:** competencias asociadas a estudiantes y egresados, vínculos de orientación y relaciones pertinentes con empresas.
- **Vista integrada:** identificador para solicitar las secciones del perfil y estado de disponibilidad de cada fuente. La fuente de cada sección se declara en el caso I-01.

Los datos de demostración serán sintéticos. No se propone replicar íntegramente una base en otra ni establecer aquí qué campos se sincronizan. La definición de identidad y propiedad detallada queda para el diseño posterior.

## 8. Justificación

Cada motor tiene una responsabilidad funcional propia y se vuelve claramente menos adecuado si se elimina:

| Motor | Datos bajo su responsabilidad | Estructura conceptual (sin modelo final) | Operaciones futuras | Reglas relevantes | Evidencia prevista |
|---|---|---|---|---|---|
| **PostgreSQL — relacional** | Dueño oficial de la identidad de referencia y del estado de asignación. | Entidades relacionadas con restricciones de integridad para plazas, elegibilidad y asignación; no se fijan tablas ni columnas. | Crear, consultar, modificar y eliminar registros propios de plazas/asignaciones; resolver R-01. | No exceder capacidad, permitir como máximo una asignación activa por estudiante y revertir con `rollback` una transacción fallida antes del `commit`. | Consultas reproducibles de capacidad, concurrencia, asignación activa y reversión. Resultados aún no ejecutados. |
| **MongoDB — documental** | Dueño del contenido flexible de expedientes, reportes mensuales y evaluaciones variables por empresa y carrera. | Documentos de expediente con reportes y evaluaciones anidados y variantes de rúbrica; no se fijan campos ni validadores finales. | Crear, consultar, modificar y eliminar contenido propio de expedientes. | Validar con JSON Schema los campos requeridos por la estructura y la rúbrica aplicable; rechazar evaluaciones incompletas. | Casos de expediente anidado, dos variantes de rúbrica, dato inválido y fuente ausente/no disponible. Resultados aún no ejecutados. |
| **Neo4j — grafo** | Dueño de relaciones de competencias, estudiantes, egresados, proyectos y empresas. | Nodos conceptuales conectados por relaciones dirigidas para coincidencias de competencias y trayectorias de contacto; no se fijan etiquetas ni propiedades finales. | Crear, consultar, modificar y eliminar relaciones propias; recomendar proyectos y explorar rutas de contacto. | Recomendar solo con coincidencias o rutas respaldadas; la ausencia de una ruta no suprime otra consulta independiente. | Casos de recomendación por competencias, ruta de dos relaciones y falta de coincidencia/camino. Resultados aún no ejecutados. |

Eliminar PostgreSQL quitaría el dueño oficial del estado de asignación y las garantías transaccionales que resuelven el cupo concurrente. Eliminar MongoDB quitaría un expediente documental adaptable a reportes y rúbricas que varían por empresa y carrera. Eliminar Neo4j quitaría la consulta funcional de competencias y trayectorias de contacto entre estudiantes, egresados y empresas. Mantener los tres está justificado por esas capacidades distintas, no por almacenar tres veces el mismo expediente.

La matriz es preliminar para E1 (§5.1): identifica datos, estructura conceptual, operaciones, reglas y evidencia prevista, pero no fija tablas, colecciones, etiquetas, propiedades, contratos de API ni sincronización. La identidad y estado oficiales pertenecen a PostgreSQL; el contenido flexible, a MongoDB; y las relaciones, a Neo4j. La aceptación de `/docs` frente al requisito de interfaz de §§7.7–8 continúa pendiente.
