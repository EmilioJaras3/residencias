# Plan de implementación — F0: entorno y esqueleto

## Objetivo

Dejar tres motores saludables en un proyecto Compose nuevo, con un repositorio reproducible y evidencia de versiones. F0 no introduce modelos, datos, dependencias del backend ni una interfaz.

## Pasos

1. Confirmar Docker, Compose, Python y Git. Comprobar puertos de host de las bases y de la futura API sin iniciar un servidor API.
2. Crear la estructura de §6 y §10 en este repositorio. Documentar supuestos, estado y alcance de la fase. Mantener las credenciales efectivas en un `.env` local ignorado.
3. Definir un proyecto Compose independiente con tres volúmenes propios, imágenes locales fijadas por tag y digest, puertos de loopback y healthchecks de cliente autenticado.
4. Validar Compose, iniciar solo este proyecto sin descargas ni build y comprobar sus tres estados. Consultar `SHOW server_version`, `db.version()` y `CALL dbms.components()`.
5. Registrar las salidas reales, anotar diferencias con la guía y guardar un commit local convencional de F0. Detener el avance hasta recibir aprobación de F1.

## Criterios de aceptación

- PostgreSQL, MongoDB y Neo4j aparecen como saludables y contestan las consultas de versión.
- Los puertos son distintos de los de otros proyectos. No se publican credenciales ni se efectúan operaciones remotas.
- El esqueleto está versionado, la evidencia es de esta fase y no existe código de negocio.

**Riesgo de entorno:** otros proyectos pueden usar el mismo motor Docker. Se utilizan un nombre Compose, puertos y volúmenes independientes, y no se opera sobre contenedores ajenos.
