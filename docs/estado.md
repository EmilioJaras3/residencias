# Estado y reanudación

## F0 — Verificada

- Se creó el repositorio independiente en la rama `f0-environment` con las carpetas requeridas. El proyecto Compose se probó con las imágenes fijadas; no se descargaron imágenes ni se compiló.
- Los tres servicios quedaron `running healthy`: PostgreSQL **16.13**, MongoDB **8.0.38** y Neo4j **2026.10.2 Community**. Se consultaron las versiones con clientes autenticados. Los comandos y resultados están en [la evidencia de F0](pruebas/evidencias/f0_versiones.md).
- Antes del arranque, los puertos de base `55433`, `57018`, `57688` y el puerto previsto de API `8001` estaban libres. F0 no levanta ninguna API.

## F1 — Propuesta E1 en revisión

- El plan de F1 se aprobó antes de redactar la [propuesta](propuesta.md). La ficha incluye la justificación preliminar de los motores y casos sintéticos del dominio.
- Consulte el [cotejo y los resultados documentales](pruebas/evidencias/f1_revision.md). No se ejecutaron operaciones contra las bases ni se modificó el entorno de F0.
- **Para reanudar:** se necesita aprobación explícita de E1 antes de preparar el plan de F2. La ejecución de F2 requiere después su propia aprobación.

## Decisiones y pendientes

- Repositorio y servicios independientes. No se modifica ni reutiliza el entorno de otros proyectos.
- La guía §7.7 exige una interfaz funcional para los usuarios definidos y §8 la sitúa sobre el backend. `/docs` y una colección de peticiones son la demostración propuesta en el encargo, pero su equivalencia con ese criterio aún no está acreditada. No se implementó una interfaz en F1.
- El servidor de memoria siguió resolviendo el directorio padre. Esta bitácora local permite reanudar sin leer ni mezclar memoria de otro repositorio.
