# Plan de implementación — F1: propuesta de aplicación (E1)

**Estado:** plan aprobado por el usuario. F1 autorizada; F2 no autorizada.

## Objetivo

Delimitar qué problema resuelve RedResidencias UPCH para residencias profesionales y servicio social y demostrar qué capacidad se perdería sin cada modelo de datos. Se mantienen el equipo de una persona, Python/FastAPI como stack propuesto y el puerto previsto `8001`; F1 no modifica el entorno de F0.

## Pasos

1. Redactar `docs/propuesta.md` con los ocho puntos de §4.1: nombre, problema, usuarios, objetivo, alcance y exclusiones, operaciones principales, datos necesarios y justificación de los tres modelos.
2. Elaborar cuatro ejemplos sintéticos, cada uno con entrada, resultado esperado y un caso límite relevante:
   - **Relacional:** asignación con cupo y exclusión de una segunda asignación activa; explicitar el resultado esperado cuando dos estudiantes compiten por el último cupo y cuándo procede el rollback.
   - **Documental:** expediente con reportes anidados y rúbricas variables según empresa y carrera.
   - **Grafo:** recomendación por competencias y ruta de contacto más corta entre estudiante, egresado y empresa.
   - **Integrado:** perfil que reúne asignación, expediente y recomendaciones con una sola respuesta; indicar cómo distinguir datos ausentes de una fuente no disponible.
3. Responder la pregunta de §4.2 para cada motor: qué capacidad concreta se pierde o se vuelve claramente menos adecuada si se elimina. Seguir las responsabilidades del dominio, no la lista de tecnologías.
4. Incluir en la propuesta una matriz **preliminar** de datos, operaciones, reglas y evidencia prevista por motor (§5.1). Distinguir la identidad y el estado oficiales de los documentos y relaciones que tienen dueño propio, sin fijar tablas ni contratos de sincronización. Mantener el objetivo de cubrir las cuatro operaciones CRUD por motor en fases posteriores.
5. Registrar supuestos nuevos en `docs/supuestos.md`. Mantener abierta la diferencia de §7.7: el PDF exige una interfaz funcional para los usuarios y el encargo propone `/docs` y una colección de peticiones. No presentar la equivalencia como aprobada ni construir una interfaz en F1.

## Verificación y cierre, después de ejecutar F1

- Cotejar `docs/propuesta.md` con §§4.1, 4.2, 5.1 y 7.1 de la guía. La ficha debe tener ocho puntos, exclusiones explícitas, tres justificaciones funcionales, una operación integrada y la matriz preliminar.
- Registrar el cotejo y la salida real de `git diff --check` en `docs/pruebas/evidencias/f1_revision.md`. Esta revisión acredita documentación, no ejecución de operaciones.
- Actualizar `task.md`, `docs/estado.md` y `walkthrough.md`, y detenerse para aprobación de E1. No iniciar F2.

**Fuera de F1:** modelos definitivos, diagrama de arquitectura, código, esquemas, carga, cambios en Docker, pruebas de motores e interfaz.
