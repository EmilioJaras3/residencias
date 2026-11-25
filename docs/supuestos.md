# Supuestos y límites del proyecto

## Confirmado por el alcance de esta fase

- F0 prepara el esqueleto del repositorio y un Compose local con tres motores; no incorpora API, modelos, datos ni reglas de negocio.
- Las imágenes se referencian por tag y digest y tienen `pull_policy: never`; la configuración no solicita descargas.
- Las credenciales efectivas viven en `.env`, excluido de Git. El archivo `.env.example` usa marcadores de posición.
- Los puertos de base se enlazan a loopback. Los nombres y volúmenes de Compose son propios de `redresidencias-upch`.

## Confirmado por el usuario para redactar E1

- **Dominio y equipo:** residencias profesionales y servicio social de la UPCH, a cargo de una persona. La aprobación del plan no equivale a la aprobación del alcance definitivo de E1.
- **Entorno:** desarrollo local con Docker Desktop y Compose. Python/FastAPI se mantiene como propuesta para las fases posteriores, no como una dependencia instalada en F0.
- **Puertos:** `55433` para PostgreSQL, `57018` para MongoDB, `57688` para Neo4j y `8001` previsto para la API futura.

## SUPUESTOS de la propuesta

- Los ejemplos de E1 son sintéticos y describen resultados esperados; no constituyen evidencia de ejecución ni acreditan reglas administrativas de la UPCH.
- La propuesta comparte un flujo de seguimiento para ambas modalidades, sin suponer que tengan los mismos requisitos institucionales.

## Diferencia con la guía que se debe resolver

La guía §§7.7 y 8 requiere una interfaz funcional para los usuarios. `/docs` más una colección de peticiones es la demostración propuesta en el encargo, no una alternativa acreditada por el PDF. Se debe aclarar esa equivalencia antes de cerrar el alcance evaluable.

## Límite de la fase F1

F1 solo documenta la propuesta. No implementa modelos definitivos, datos, API, interfaz, carga inicial, scripts de negocio ni tareas de F2. Los contenedores y sus credenciales locales no se modifican en esta fase.
