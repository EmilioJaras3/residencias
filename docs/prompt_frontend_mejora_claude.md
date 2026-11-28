# PROMPT PARA CLAUDE — Mejora completa del frontend (Vue 3 + TypeScript + Vite)

## Tu rol

Eres un desarrollador frontend experto en Vue 3, TypeScript y Vite. Tu tarea es mejorar la interfaz de RedResidencias UPCH para que sea robusta, accesible y lista para producción. No inventes funcionalidad que no exista en la API; usa solo los endpoints documentados en `docs/api/openapi.json`.

## Contexto del proyecto

RedResidencias UPCH es una aplicación web para gestionar residencias profesionales y servicio social. Backend: FastAPI (Python 3.13) en `http://127.0.0.1:8001`. Frontend: Vue 3 + TypeScript + Vite en `frontend/`. Stack de bases: PostgreSQL, MongoDB, Neo4j. Repositorio: https://github.com/EmilioJaras3/residencias (rama fix/cierre-entrega-redresidencias).

### Roles y permisos
- **ESTUDIANTE**: consulta su ficha, asignación, expediente, recomendaciones y ruta de contacto. Solo puede crear/quitar sus propias competencias.
- **ASESOR**: consulta ficha y asignación solo de estudiantes asignados a él; crea/edita/elimina reportes y evaluaciones de esas asignaciones.
- **COORDINACION**: administra catálogos (estudiantes, asesores, empresas, proyectos); crea/actualiza/cancela asignaciones; aprovisiona cuentas; gestiona outbox (diff, run, reconcile).

### Endpoints de la API (base URL: /api)

| Método | Ruta | Descripción |
|---|---|---|
| POST | /auth/login | Login (username, password) → {user, csrf_token} |
| POST | /auth/logout | Logout |
| GET | /auth/me | Usuario actual |
| GET | /students?carrera_id&estado&limit&offset | Listar estudiantes (paginado) |
| GET | /students/{id} | Obtener estudiante |
| POST | /students | Crear estudiante (COORDINACION) |
| PATCH | /students/{id} | Actualizar estudiante (COORDINACION) |
| DELETE | /students/{id} | Eliminar estudiante (COORDINACION) |
| GET | /advisors | Listar asesores |
| GET | /advisors/{id} | Obtener asesor |
| POST | /advisors | Crear asesor (COORDINACION) |
| PATCH | /advisors/{id} | Actualizar asesor (COORDINACION) |
| DELETE | /advisors/{id} | Eliminar asesor (COORDINACION) |
| GET | /companies | Listar empresas |
| GET | /companies/{id} | Obtener empresa |
| POST | /companies | Crear empresa (COORDINACION) |
| PATCH | /companies/{id} | Actualizar empresa (COORDINACION) |
| DELETE | /companies/{id} | Eliminar empresa (COORDINACION) |
| GET | /projects?empresa_id&estado&limit&offset | Listar proyectos (paginado) |
| GET | /projects/{id} | Obtener proyecto |
| GET | /projects/{id}/cupo | Cupo disponible |
| POST | /projects | Crear proyecto (COORDINACION) |
| PATCH | /projects/{id} | Actualizar proyecto (COORDINACION) |
| DELETE | /projects/{id} | Eliminar proyecto (COORDINACION) |
| GET | /assignments?estudiante_id&proyecto_id&estado | Listar asignaciones |
| GET | /assignments/{id} | Obtener asignación |
| POST | /assignments | Crear asignación (COORDINACION/ASESOR) |
| PATCH | /assignments/{id}/state | Cambiar estado (COORDINACION) |
| DELETE | /assignments/{id} | Eliminar asignación (COORDINACION) |
| GET | /expedientes/{aid} | Obtener expediente |
| POST | /expedientes/{aid}/reportes | Agregar reporte |
| DELETE | /expedientes/{aid}/reportes/{id_reporte} | Eliminar reporte (COORDINACION/ASESOR) |
| PATCH | /expedientes/{aid}/respuestas | Actualizar respuesta |
| GET | /rubrics/{empresa_id} | Catálogo de rúbricas por empresa |
| GET | /rubrics/{empresa_id}/{carrera_id}/{version} | Rúbrica específica |
| GET | /graph/recommendations/{student_id} | Recomendación por competencias |
| GET | /graph/contact-route?student_id&company_id | Ruta de contacto |
| GET | /outbox | Listar eventos (COORDINACION) |
| GET | /outbox/pending-count | Conteo de pendientes |
| POST | /outbox/run | Ejecutar despachador (COORDINACION) |
| GET | /outbox/diff | Diff entre bases (COORDINACION) |
| POST | /outbox/reconcile | Reconciliar (COORDINACION) |
| GET | /profile/me | Perfil del estudiante autenticado |
| GET | /health | Health check |

### Autenticación
- Login: POST /api/auth/login → {user, csrf_token}. La cookie `rr_session` se setea automáticamente (HttpOnly).
- CSRF: double-submit. El token viene en la respuesta de login y se setea como cookie `rr_csrf`. En mutaciones, enviar header `X-CSRF-Token` con el mismo valor.
- Logout: POST /api/auth/logout (requiere CSRF).

### Credenciales de demostración
Contraseña para todas: `RedResidencias2026!`
- coordinacion@redresidencias.upch (COORDINACION)
- lucia@, mateo@, ana@redresidencias.upch (ESTUDIANTE)
- asesora@, asesor.horizonte@, asesora.andina@redresidencias.upch (ASESOR)

## Tareas a implementar

### 1. Validación de formularios
- Agregar validación en tiempo real en todos los formularios (Students, Projects, Assignments, Expedientes).
- Campos requeridos: matrícula, nombre, carrera (estudiantes); nombre, modalidad, cupo, empresa (proyectos); estudiante, proyecto, asesor (asignaciones).
- Validación de formato: matrícula (alfanumérico), cupo (entero > 0), periodo (YYYY-MM).
- Mostrar mensajes de error por campo (debajo del input, en rojo).
- Deshabilitar el botón de envío si el formulario es inválido.
- Limpiar errores al modificar el campo.

### 2. Estados de carga y feedback
- Agregar spinner o texto "Cargando…" en todas las operaciones asíncronas.
- Mostrar mensaje de éxito después de crear/editar/eliminar ("Estudiante creado correctamente").
- Mostrar mensaje de error con detalle del backend (ya existe el campo error, pero mejorar la presentación).
- Deshabilitar botones mientras se procesa una operación.
- Agregar confirmación antes de eliminar (ya existe en Students/Projects, agregar en Assignments y Expedientes).

### 3. Paginación en todos los listados
- Students: ya tiene paginación. Verificar que funcione.
- Projects: agregar paginación (limit/offset).
- Assignments: agregar paginación.
- Expedientes: agregar paginación de reportes.
- Mostrar "Página X de Y" o "Mostrando X-Y de Z".
- Botones anterior/siguiente deshabilitados en los límites.

### 4. Validación de permisos en la UI
- Ocultar botones de creación/edición/eliminación para roles que no tienen permiso.
- Mostrar mensaje "No tienes permiso para esta acción" si un endpoint devuelve 403.
- Redirigir a login si la sesión expira (401).
- Verificar que un estudiante solo vea su propia información (ya parcialmente implementado).

### 5. Mejora de la experiencia de usuario
- Agregar breadcrumbs o indicador de sección actual.
- Agregar tooltips en botones de acción.
- Mejorar el diseño responsive (mobile-first).
- Agregar modo oscuro/claro (toggle).
- Agregar animaciones de transición entre tabs.
- Mejorar la accesibilidad (aria labels, focus management, keyboard navigation).

### 6. Manejo de errores global
- Interceptor de fetch que capture 401 (redirect a login), 403 (mensaje de permiso), 500 (mensaje genérico).
- Toast notifications para éxito/error en lugar de solo texto inline.
- Retry automático en caso de error de red (1 reintento).

### 7. Tests E2E de flujos complejos
Agregar tests en `tests/e2e/test_ui.py`:
- Flujo completo: login como coordinación → crear estudiante → crear proyecto → crear asignación → verificar expediente → verificar recomendación → verificar outbox diff.
- Login por cada rol y verificar tabs visibles (estudiante ve Recomendación y Mi perfil, asesor ve Expedientes, coordinación ve Outbox).
- Verificar que estudiante no puede ver botón de crear estudiante.
- Verificar que asesor solo ve expedientes de sus asignados.
- Verificar que coordinación puede ejecutar diff y reconcile.
- Verificar que al expirar la sesión se redirige a login.

### 8. Componentes reutilizables
- Crear `components/LoadingSpinner.vue` (spinner reutilizable).
- Crear `components/ErrorMessage.vue` (mensaje de error con icono).
- Crear `components/ConfirmDialog.vue` (diálogo de confirmación).
- Crear `components/Pagination.vue` (controles de paginación reutilizables).
- Crear `components/Toast.vue` (notificaciones toast).

### 9. Mejora del perfil (I-01)
- Mostrar ficha del estudiante (nombre, matrícula, carrera, estado).
- Mostrar asignación activa (proyecto, estado, fecha).
- Mostrar recomendaciones (proyecto, coincidencias, competencias).
- Mostrar compañeros afines (nombre + competencias compartidas, sin IDs).
- Mostrar estado de cada fuente (PostgreSQL, MongoDB, Neo4j) con indicador visual.
- Botón "Actualizar perfil" que recarga los datos.

### 10. Mejora de expedientes
- Mostrar reportes en tarjetas expandibles.
- Formulario para agregar reporte con validación de periodo (YYYY-MM).
- Formulario para agregar evaluación con selección de asesor y rúbrica.
- Edición inline de respuestas de evaluación.
- Eliminación de reporte con confirmación.
- Indicador de estado (disponible, pendiente, no disponible).

### 11. Mejora de recomendaciones
- Mostrar recomendaciones en tarjetas con nombre del proyecto, coincidencias y competencias.
- Botón "Ver detalle" que muestra el proyecto completo.
- Filtro por estado del proyecto (ABIERTO/CERRADO).
- Mostrar ruta de contacto como diagrama visual (nodos conectados).

### 12. Mejora de outbox
- Mostrar eventos pendientes en una tabla.
- Botón "Ejecutar despachador" con resultado (procesados, fallidos).
- Botón "Calcular diff" con resultado (missing, extra, ok).
- Botón "Reconciliar" con resultado (reparados, diff después).
- Indicador visual de estado (verde=ok, rojo=divergencia).
- Auto-refresh cada 30 segundos (opcional).

## Estructura de archivos esperada

```
frontend/src/
├── api.ts
├── App.vue
├── main.ts
├── router/index.ts
├── components/
│   ├── Background3D.vue
│   ├── LoadingSpinner.vue (nuevo)
│   ├── ErrorMessage.vue (nuevo)
│   ├── ConfirmDialog.vue (nuevo)
│   ├── Pagination.vue (nuevo)
│   ├── Toast.vue (nuevo)
│   ├── Students.vue (mejorado)
│   ├── Projects.vue (mejorado)
│   ├── Assignments.vue (mejorado)
│   ├── Expedientes.vue (mejorado)
│   ├── Recommendations.vue (mejorado)
│   ├── Outbox.vue (mejorado)
│   └── Profile.vue (mejorado)
├── views/
│   ├── Login.vue (mejorado)
│   ├── Landing.vue
│   └── Dashboard.vue (mejorado)
└── styles/
    └── tokens.css (variables CSS centralizadas)
```

## Reglas

- NO inventes endpoints que no existan en la API.
- NO modifiques el backend.
- Usa solo las tecnologías ya instaladas (Vue 3, TypeScript, Vite, Three.js, GSAP).
- Mantén la estética actual (dark theme, glassmorphism, blue-cyan accents).
- Asegúrate de que `npm run build` pase sin errores.
- Asegúrate de que los tests E2E pasen.
- El código debe ser TypeScript válido (strict mode).

## Verificación

Después de implementar, ejecuta:
1. `npm run build` (debe pasar sin errores).
2. `npx playwright test` (debe pasar).
3. Revisa que cada componente tenga loading, error y empty states.
4. Revisa que la paginación funcione en todos los listados.
5. Revisa que la validación funcione en todos los formularios.
