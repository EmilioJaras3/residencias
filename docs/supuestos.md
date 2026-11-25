# Supuestos y límites del proyecto

## Confirmado por el alcance de esta fase

- F0 prepara el esqueleto del repositorio y un Compose local con tres motores; no incorpora API, modelos, datos ni reglas de negocio.
- Las imágenes se referencian por tag y digest y tienen `pull_policy: never`; la configuración no solicita descargas.
- Las credenciales efectivas viven en `.env`, excluido de Git. El archivo `.env.example` usa marcadores de posición.
- Los puertos de base se enlazan a loopback. Los nombres y volúmenes de Compose son propios de `redresidencias-upch`.

## Confirmado por el usuario al aprobar E1

- **Dominio y equipo:** residencias profesionales y servicio social de la UPCH, a cargo de una persona. El Entregable 1 fue aprobado antes de planificar F2.
- **Entorno:** desarrollo local con Docker Desktop y Compose. Python/FastAPI se mantiene como propuesta para las fases posteriores, no como una dependencia instalada en F0.
- **Puertos:** `55433` para PostgreSQL, `57018` para MongoDB, `57688` para Neo4j y `8001` previsto para la API futura.

## SUPUESTOS de la propuesta

- Los ejemplos de E1 son sintéticos y describen resultados esperados; no constituyen evidencia de ejecución ni acreditan reglas administrativas de la UPCH.
- La propuesta comparte un flujo de seguimiento para ambas modalidades, sin suponer que tengan los mismos requisitos institucionales.

## SUPUESTOS del modelado para revisión de E2

- El cupo cuenta asignaciones activas simultáneas. Finalizar o cancelar libera ocupación; cerrar un proyecto impide nuevas asignaciones y no borra el historial.
- La entidad `empresa` representa a la organización receptora de cualquiera de las dos modalidades. Se propone un asesor académico obligatorio y un asesor empresarial opcional por asignación.
- Se propone un reporte por periodo mensual por expediente. La rúbrica aplicable se identifica por empresa, carrera y versión; estas referencias de diseño no prueban criterios administrativos de la UPCH.

## Diferencia con la guía que se debe resolver

La guía §§7.7 y 8 requiere una interfaz funcional para los usuarios. `/docs` más una colección de peticiones es la demostración propuesta en el encargo, no una alternativa acreditada por el PDF. Se debe aclarar esa equivalencia antes de cerrar el alcance evaluable.

## Límite de la fase F2

F2 documenta los modelos lógicos y las reglas. No implementa bases, datos semilla, API, interfaz, sincronización ni tareas de F3. Los contenedores y sus credenciales locales no se modifican en esta fase.


## Supuestos explícitos añadidos por la revisión E2 del 2026-11-25

- Se propone que Coordinación aprovisione y desactive cuentas Estudiante/Asesor; cuentas de Coordinación requieren provisión controlada por una persona autorizada. El flujo operativo, recuperación de cuenta y verificación institucional no están definidos ni verificados. No hay auto-registro público, contraseñas predeterminadas ni datos personales reales.
- Se propone un solo rol cerrado por cuenta, con Estudiante/Asesor vinculado 1:1 a su fila de dominio; Coordinación carece de FK a persona. Esta separación técnica no prueba que el procedimiento de aprovisionamiento institucional esté acordado.
- PostgreSQL será el único almacén de cuentas, roles y sesiones. Los perfiles y ownership se comprobarán en el servidor en cada operación. El diseño no se ha implementado ni validado en runtime.
- La clave API compartida exigida por el encargo se interpreta como secreto de servicio exclusivamente server-side, no como credencial de usuario ni bypass de RBAC. La revisión de E3 deberá alinear las notas de UI que hoy describen autenticación solo con clave.
