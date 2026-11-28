# Propuesta de aplicación: RedResidencias UPCH

RedResidencias UPCH propone apoyar la gestión de residencias profesionales y servicio social, desde la asignación hasta el seguimiento y la consulta de información. La propuesta distribuye responsabilidades entre PostgreSQL, MongoDB y Neo4j porque cada motor aporta una capacidad distinta; no plantea mantener tres copias completas de los mismos datos. Los casos de esta ficha son ejemplos sintéticos de comportamiento esperado, no resultados observados ni pruebas ejecutadas.

## 1. Nombre

**RedResidencias UPCH**: aplicación de apoyo a la gestión de residencias profesionales y servicio social de la Universidad Politécnica de Chiapas.

## 2. Problema

La propuesta parte de un escenario de trabajo por validar —no de una afirmación sobre una práctica institucional comprobada—: la información de plazas, expedientes y relaciones podría recibirse en hojas de cálculo separadas y correos. Esa fragmentación hipotética dificulta reunir el contexto necesario para coordinar una asignación, revisar reportes y evaluaciones, o explorar vínculos pertinentes.

En ese escenario, una asignación necesita reglas consistentes de cupo y estado; un expediente reúne reportes y evaluaciones que pueden variar por empresa y carrera; y una recomendación de proyecto o de contacto depende de competencias y relaciones. La propuesta reúne esas consultas detrás de una aplicación, con una fuente oficial de identidad y estado, un dueño para el contenido flexible del expediente y otro para las relaciones del grafo.

## 3. Usuarios

- **Estudiante:** inicia sesión con cuenta individual y consulta/gestiona únicamente sus competencias explícitamente asociadas; lee su perfil, asignación, reportes, recomendaciones y rutas.
- **Coordinación:** inicia sesión con cuenta individual y gestiona catálogos oficiales, asignaciones y aprovisionamiento de cuentas; consulta información consolidada para atender casos.
- **Asesor:** inicia sesión con cuenta individual y accede solo a estudiantes asignados y a reportes/evaluaciones autorizados por RD-06. Comprende los asesores académicos y empresariales existentes, sin añadir un cuarto perfil de acceso.

Los egresados pueden aparecer como entidades de contacto en una recomendación, pero no se los define como usuarios del sistema. Los únicos perfiles de cuenta son **Estudiante**, **Coordinación** y **Asesor**. La clave API mínima compartida por entorno es una credencial de servicio del backend, no una cuenta, sesión, rol ni sustituto de autorización por persona; su valor no se expone en el navegador.

## 4. Objetivo

Permitir que la coordinación gestione las asignaciones de residencias y servicio social sin exceder el cupo, con un máximo de una asignación activa por estudiante. Los estudiantes podrán consultar su asignación y recibir recomendaciones de proyectos por competencias y rutas de contacto justificadas; los asesores podrán registrar y consultar reportes mensuales y evaluaciones en el expediente. El resultado futuro será demostrable mediante los cuatro casos sintéticos de §6 y operaciones de creación, consulta, modificación y eliminación (CRUD) en las responsabilidades propias de los tres motores. Esta propuesta no autoriza F2 ni fija esquemas definitivos.

## 5. Alcance

El dominio propuesto comprende residencias profesionales y servicio social: plazas y asignaciones; expedientes con reportes y evaluaciones variables; y relaciones de competencias, egresados y empresas que permitan orientar contactos. La integración presentará una vista del estudiante sin convertirla en una copia completa de las tres bases. La aplicación incluye una interfaz web funcional para estudiantes, coordinación y asesores académicos o de empresa, conectada exclusivamente mediante la API.

**Incluido en el objetivo funcional futuro:** una aplicación coordinada por Python/FastAPI, operaciones CRUD demostrables en cada motor y datos sintéticos reproducibles. La interfaz web cubre de forma completa las tareas de los usuarios definidos y presenta navegación, listados, formularios, validación, confirmación de cambios y estados de carga, vacío, error, indisponibilidad y resultado parcial. Las operaciones de creación, consulta, modificación y eliminación se realizan a través de la API; el navegador nunca se conecta directamente a las bases. El diseño debe ser adaptable a pantallas móviles y de escritorio.

**Exclusiones del proyecto:** OAuth avanzado, microservicios, transacciones distribuidas, servicios en la nube, Kafka, Debezium y motores de base de datos adicionales. No hay auto-registro público ni perfiles distintos de Estudiante, Coordinación y Asesor. Se conserva la clave API mínima compartida exigida por el encargo maestro como secreto exclusivamente del servidor, subordinado a la autenticación individual y autorización de cada operación. No se incorporan funciones ajenas al dominio por conveniencia técnica.

**Fuera de F1 (límite de fase, no exclusión del objetivo futuro):** implementación de código o interfaz, modelos o diccionarios definitivos, tablas, colecciones o etiquetas finales, contratos de sincronización, carga de datos, pruebas de motores y cambios al entorno de F0. En fases de implementación, solo los repositorios de la aplicación hablarán con las bases; clientes y demostraciones no se conectarán directamente a ellas, salvo los scripts autorizados de carga y prueba de base. Ningún motor será un espejo completo de los otros.

**Interfaz funcional autorizada:** el 2026-11-24 el usuario autorizó incorporar y desarrollar la interfaz completa: «autorizo ponerlo dentro y desarolalo bien comepleto no lo minimo lo masximo». El 2026-11-25 autorizó además «si autorizaas tambien cuentas y permisos para esos perfilesz». Esta última autorización revisa E1/E2: se proponen cuentas y permisos individuales para exactamente Estudiante, Coordinación y Asesor, sin auto-registro público. `/docs` sigue siendo documentación de API y no se presentará como interfaz de usuario. La clave API del servidor no concede permisos personales.

### Matriz preliminar de permisos por perfil

La política es de denegación por defecto; el servidor autentica identidad y sesión y autoriza cada operación y objeto. Ocultar controles en la UI no es control de acceso. El detalle de relaciones, ownership e índices queda en E2 (RD-13/RD-14).

| Perfil | Permitido, con alcance de propiedad explícito | No permitido por defecto |
|---|---|---|
| Estudiante | Consultar su propia ficha, asignación y expediente; agregar o quitar solo sus relaciones `TIENE_COMPETENCIA`; consultar recomendaciones y rutas; cambiar su contraseña y cerrar sus propias sesiones. | Leer o modificar otros estudiantes, asignaciones, documentos, evaluaciones, catálogos, cuentas ajenas o relaciones de contacto. No modifica su ficha, asignación ni expediente. |
| Asesor | Consultar ficha y asignación de estudiantes vinculados a una asignación donde figura como asesor; crear, consultar, editar o eliminar reportes/evaluaciones de ese contexto solo si está autorizado por RD-06; gestionar su propia cuenta. | Acceder a estudiantes, asignaciones o documentos ajenos/no asignados; cambiar perfiles, estados de asignación, catálogos, competencias declaradas, cuentas o relaciones del grafo. |
| Coordinación | Consultar catálogos y datos mínimos de asignaciones para administrarlas; crear/editar catálogos y asignaciones conforme a RD-03–07; dar de alta, desactivar/reactivar cuentas e iniciar su restablecimiento; mantener `REQUIERE_COMPETENCIA`, `CONOCE_EGRESADO` y `VINCULADO_A` con extremos válidos; gestionar su propia cuenta. | Acceder por defecto a expedientes, reportes o evaluaciones; modificar `TIENE_COMPETENCIA` por el estudiante o la arista derivada `OFRECE_PROYECTO`; leer hashes, secretos o sesiones ajenas; borrar registros con dependencias protegidas por RD-07. |

No se asume auto-provisión de cuentas: se propone aprovisionamiento por Coordinación para perfiles Estudiante y Asesor, y provisión controlada de cuentas de Coordinación. No se proponen credenciales predeterminadas ni datos personales reales.

## 6. Operaciones

Las siguientes cuatro situaciones son **casos sintéticos**. Cada resultado es esperado y sirve para delimitar el comportamiento futuro; no describe una ejecución real.

### Caso R-01 — Última plaza para dos estudiantes

- **Entrada:** una residencia tiene capacidad disponible de una plaza; dos estudiantes distintos, ambos elegibles, solicitan esa última plaza de manera concurrente.
- **Resultado esperado:** exactamente una solicitud termina como asignación confirmada y la otra no obtiene plaza por falta de cupo. No se elige de antemano un ganador: cualquiera puede ser el único éxito, pero nunca ambos.
- **Interacción de UI:** coordinación selecciona proyecto, estudiante y asesores en un formulario accesible; ve el cupo/estado consultado y recibe el resultado de la API. Si el cupo cambió, el formulario explica el rechazo y permite actualizar la vista; no anuncia éxito cuando el servidor no confirmó la asignación.
- **Borde y regla de concurrencia:** la comprobación y reserva del cupo deben ser atómicas; para dos solicitudes elegibles concurrentes por la última plaza, exactamente una se confirma y no se predetermina cuál. Se rechaza toda segunda asignación activa para un mismo estudiante.
- **Escenario hipotético separado de rollback:** en una operación de un único escritor, sin otra solicitud concurrente que haya confirmado la plaza, si la escritura falla antes del `commit`, se ejecuta `rollback` explícito y esa operación deja el cupo disponible. Esta expectativa no se aplica a un caso donde otro escritor ya confirmó la asignación.

### Caso D-01 — Expediente con rúbrica variable

- **Entrada:** expediente sintético de **Lucía Ramos** en **Empresa Horizonte**, carrera **Ingeniería Ambiental**, con un reporte mensual anidado que contiene una evaluación. Se consideran dos variantes ilustrativas de rúbrica: (1) para Empresa Horizonte e Ingeniería Ambiental, pertinencia del método ambiental y seguridad de campo; (2) para **Empresa Andina** e **Ingeniería Industrial**, mejora de procesos y coordinación de equipo. Son ejemplos de criterios, no una estructura de datos final.
- **Resultado esperado:** el reporte y su evaluación se conservan dentro del expediente con el contexto de empresa y carrera que permite interpretar la variante aplicable, sin exigir campos idénticos para todas las rúbricas.
- **Interacción de UI:** el asesor consulta el expediente, registra o edita el reporte y su evaluación, elige la rúbrica vigente según empresa/carrera y puede revisar la versión aplicada. Los errores de validación identifican el campo/criterio que debe corregirse; borrar contenido requiere confirmación.
- **Borde y regla:** se prevé validar con JSON Schema la estructura del expediente y los campos requeridos por la variante aplicable. Una evaluación sin un criterio requerido se rechaza y no se guarda como completa. Un expediente sin reportes se distingue de uno cuya fuente documental no pudo consultarse.

### Caso G-01 — Proyectos compatibles y ruta de contacto

- **Entrada:** **Mateo Silva** declara las competencias **SIG** y **muestreo ambiental**. La pregunta de recomendación compara dos proyectos: **Monitoreo de cuencas**, que requiere SIG y muestreo ambiental, y **Cartografía de cobertura vegetal**, que requiere SIG y teledetección. Como pregunta separada, se busca una ruta dirigida de contacto desde Mateo hasta **Empresa Andina**; existe la secuencia **Mateo Silva → Ana Torres** (egresada) → **Empresa Andina**, y no existe una relación directa Mateo→Empresa Andina.
- **Resultado esperado:** la recomendación de proyectos coloca Monitoreo de cuencas antes que Cartografía de cobertura vegetal porque comparte dos competencias frente a una. Independientemente, la consulta de contacto informa la ruta dirigida más corta de dos relaciones estudiante→egresada→empresa. Son dos consultas distintas: el resultado de una no depende del de la otra.
- **Interacción de UI:** el estudiante ve una lista ordenada de proyectos con las competencias coincidentes y, por separado, una acción para consultar la ruta de contacto. Los mensajes «sin proyectos coincidentes» y «sin ruta de contacto» se muestran de manera independiente; ambos tienen estados de carga, error y fuente no disponible.
- **Borde y regla:** si ningún proyecto comparte competencias, la pregunta de proyectos devuelve que no hay coincidencia; si no existe una ruta dirigida de contacto, esa pregunta devuelve que no hay camino. La ausencia de camino no suprime una recomendación de proyecto válida y la falta de coincidencia de proyecto no suprime una ruta de contacto. Ningún resultado se inventa y una fuente de grafo no disponible se distingue de una búsqueda sin resultados.

### Caso I-01 — Perfil integrado de estudiante

- **Entrada:** consulta lógica del perfil sintético de **Lucía Ramos**.
- **Resultado esperado:** una respuesta muestra su identidad y asignación activa a **Seguimiento de manantiales** desde PostgreSQL; el reporte de Empresa Horizonte desde MongoDB; y **Monitoreo de cuencas** como proyecto sugerido junto con **Mateo Silva** como compañero afín por compartir SIG, desde Neo4j. Es una consulta, no una segunda asignación. La vista identifica cada fuente y comunica su estado por separado.
- **Borde y regla:** si una fuente responde correctamente y confirma que no existe un dato, se presenta como **ausente confirmado**. Si no se pudo consultar esa fuente, se presenta como **no disponible**. No se interpreta un error como ausencia ni se reporta un perfil completo cuando alguna fuente está indisponible.
- **Interacción de UI:** el perfil muestra cada sección y su fuente. Un dato ausente confirmado se presenta distinto de una fuente no disponible; los errores parciales no esconden las secciones que sí respondieron y ofrecen una acción de reintento.
- **Contrato de entrega:** `GET /api/profile/me` compone el perfil del estudiante autenticado. La excepción aprobada para I-01 muestra únicamente el nombre y las competencias compartidas de compañeros activos; no permite consultar sus fichas, asignaciones ni expedientes. Cada fuente comunica disponibilidad de forma independiente.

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

La matriz es preliminar para E1 (§5.1): identifica datos, estructura conceptual, operaciones, reglas y evidencia prevista, pero no fija tablas, colecciones, etiquetas, propiedades, contratos de API ni sincronización. La identidad y estado oficiales pertenecen a PostgreSQL; el contenido flexible, a MongoDB; y las relaciones, a Neo4j. Por autorización posterior del usuario, el alcance incluye UI funcional; /docs es referencia de API y no se propone como sustituto de §§7.7–8.
