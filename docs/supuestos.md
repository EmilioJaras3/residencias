# Supuestos y límites de F0

## Confirmado por el alcance de esta fase

- F0 prepara el esqueleto del repositorio y un Compose local con tres motores; no incorpora API, modelos, datos ni reglas de negocio.
- Las imágenes se referencian por tag y digest y tienen `pull_policy: never`; la configuración no solicita descargas.
- Las credenciales efectivas viven en `.env`, excluido de Git. El archivo `.env.example` usa marcadores de posición.
- Los puertos de base se enlazan a loopback. Los nombres y volúmenes de Compose son propios de `redresidencias-upch`.

## SUPUESTOS por confirmar antes de F1

- **SUPUESTO — Dominio y equipo:** el caso de trabajo será residencias profesionales y servicio social de la UPCH, a cargo de una persona. No se ha aprobado el alcance definitivo.
- **SUPUESTO — Entorno:** el desarrollo será local con Docker Desktop y Compose. Python/FastAPI se mantiene como propuesta para las fases posteriores, no como una dependencia instalada en F0.
- **SUPUESTO — Puertos:** `55433` para PostgreSQL, `57018` para MongoDB, `57688` para Neo4j y `8001` previsto para la API futura. F0 no inicia la API.

## Diferencia con la guía que se debe resolver

La guía §§7.7 y 8 requiere una interfaz funcional para los usuarios. `/docs` más una colección de peticiones es la demostración propuesta en el encargo, no una alternativa acreditada por el PDF. Se debe aclarar esa equivalencia antes de cerrar el alcance evaluable.

## Fuera de alcance

No se implementan modelos, datos, API, interfaz, carga inicial, scripts de negocio ni tareas de F1. Solo se generan credenciales locales para estos contenedores; no se operan contenedores ajenos.
