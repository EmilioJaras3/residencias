# Estado y reanudación

## F0 — Verificada

- Se creó el repositorio independiente en la rama `f0-environment` con las carpetas requeridas. El proyecto Compose se probó con las imágenes fijadas; no se descargaron imágenes ni se compiló.
- Los tres servicios quedaron `running healthy`: PostgreSQL **16.13**, MongoDB **8.0.38** y Neo4j **2026.10.2 Community**. Se consultaron las versiones con clientes autenticados. Los comandos y resultados están en [la evidencia de F0](pruebas/evidencias/f0_versiones.md).
- Antes del arranque, los puertos de base `55433`, `57018`, `57688` y el puerto previsto de API `8001` estaban libres. F0 no levanta ninguna API.

## F1 — Propuesta E1 aprobada

- El plan de F1 se aprobó antes de redactar la [propuesta](propuesta.md). La ficha incluye la justificación preliminar de los motores y casos sintéticos del dominio.
- Consulte el [cotejo y los resultados documentales](pruebas/evidencias/f1_revision.md). No se ejecutaron operaciones contra las bases ni se modificó el entorno de F0.
- E1 y el plan de F2 recibieron aprobaciones explícitas por separado.

## F2 — Modelado E2 en revisión

- El [modelo conceptual](modelos/conceptual.md) se desglosa en los modelos [relacional](modelos/relacional.md), [documental](modelos/documental.md) y [de grafo](modelos/grafo.md). El [diccionario](modelos/diccionario_datos.md) y las [reglas del dominio](modelos/reglas_dominio.md) reúnen las referencias y responsabilidades.
- La [evidencia de F2](pruebas/evidencias/f2_revision.md) corresponde al cotejo documental, no a pruebas de bases ni a una implementación.
- **Para reanudar:** obtener la aprobación de E2 antes de preparar el plan de F3. No se han ejecutado cambios de arquitectura, Docker o persistencia.

## Decisiones y pendientes

- Repositorio y servicios independientes. No se modifica ni reutiliza el entorno de otros proyectos.
- La guía §7.7 exige una interfaz funcional para los usuarios definidos y §8 la sitúa sobre el backend. `/docs` y una colección de peticiones son la demostración propuesta en el encargo, pero su equivalencia con ese criterio aún no está acreditada. No se implementó una interfaz en F1.
- El servidor de memoria siguió resolviendo el directorio padre. Esta bitácora local permite reanudar sin leer ni mezclar memoria de otro repositorio.
