# Entorno verificado — F0

RedResidencias UPCH cuenta con un repositorio y tres servicios de datos locales independientes, sin código de negocio ni datos semilla.

1. **Preflight:** Docker 29.6.2, Compose 5.3.1 y Python 3.13.7. Los cuatro puertos propuestos estaban libres antes del arranque.
2. **Arranque:** `docker compose up -d` con `--no-build --pull never --wait` reportó tres servicios saludables. Los puertos de las bases solo se publican en `127.0.0.1`.
3. **Versiones autenticadas:** PostgreSQL 16.13, MongoDB 8.0.38 y Neo4j 2026.10.2 Community. `CALL dbms.components()` reportó soporte de Cypher 5 y 25.

[Comandos y salidas observadas](docs/pruebas/evidencias/f0_versiones.md) · [Estado y reanudación](docs/estado.md)

**Puerta:** no se inició F1. Esta evidencia acredita el entorno, no los modelos, las operaciones ni la integración.
