# Estado y reanudación

## F0 — Verificada; en espera de aprobación

- Se creó el repositorio independiente en la rama `f0-environment` con las carpetas requeridas. El proyecto Compose se probó con las imágenes fijadas; no se descargaron imágenes ni se compiló.
- Los tres servicios quedaron `running healthy`: PostgreSQL **16.13**, MongoDB **8.0.38** y Neo4j **2026.10.2 Community**. Se consultaron las versiones con clientes autenticados. Los comandos y resultados están en [la evidencia de F0](pruebas/evidencias/f0_versiones.md).
- Antes del arranque, los puertos de base `55433`, `57018`, `57688` y el puerto previsto de API `8001` estaban libres. F0 no levanta ninguna API.
- F1 no iniciada. Para reanudar, confirme los [supuestos](supuestos.md) y apruebe el paso a la planificación de F1. El plan de F1 requiere su propia aprobación antes de ejecutar la fase.

## Decisiones y pendientes

- Repositorio y servicios independientes. No se modifica ni reutiliza el entorno de otros proyectos.
- La guía §7.7 exige una interfaz funcional para los usuarios definidos y §8 la sitúa sobre el backend. `/docs` y una colección de peticiones son la demo propuesta en el encargo, pero su equivalencia con ese criterio todavía no está acreditada. No afecta el entorno de F0; debe aclararse antes de cerrar el alcance evaluable.
- El servidor de memoria siguió resolviendo el directorio padre. Esta bitácora local permite reanudar sin leer ni mezclar memoria de otro repositorio.
