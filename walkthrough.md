# Recorrido de implementación — RedResidencias UPCH

**Estado al 2026-11-25:** F0–F4 cerradas; F5–F7 en curso. La UI funcional completa está en alcance por autorización del usuario; `/docs` será referencia de API, no sustituto de interfaz.

## Qué está construido

1. **Entorno reproducible.** Tres motores fijados y saludables: PostgreSQL 16.13, MongoDB 8.0.38 y Neo4j 2026.10.2 Community. Versiones y comandos en [evidencia F0](docs/pruebas/evidencias/f0_versiones.md).
2. **Diseño aprobado.** Propuesta con cuatro casos E1, modelos por motor, diccionario de datos y reglas RD-01–RD-14 en [docs/modelos](docs/modelos/). La arquitectura y las decisiones tecnológicas están en [docs/arquitectura.md](docs/arquitectura.md) y [docs/decisiones-tecnologicas.md](docs/decisiones-tecnologicas.md).
3. **Tres bases operativas.** PostgreSQL concentra identidad, catálogo, estado de asignación y outbox; MongoDB guarda expedientes y rúbricas versionadas; Neo4j guarda competencias y contactos. La semilla usa los mismos UUID en los tres motores.
4. **Bootstrap idempotente.** `scripts/bootstrap.py` aplica DDL, validadores, restricciones y semilla; `--reset` recrea desde cero. `scripts/check_consistency.py` verifica referencias cruzadas.
5. **Pruebas reales.** 38 casos contra motores vivos: 13 relacionales, 9 documentales, 8 de grafo y 8 de coherencia. Incluyen concurrencia por el último cupo, rollback, rechazo de documentos inválidos y las consultas G-01.

## Cómo verificarlo

```powershell
docker compose up -d --wait
.\.venv\Scripts\python.exe scripts\bootstrap.py
.\.venv\Scripts\python.exe scripts\check_consistency.py
.\.venv\Scripts\python.exe -m pytest database -v
```

Salida esperada al cierre de F4: `38 passed`. La corrida real está en [evidencia F4](docs/pruebas/evidencias/f4_pruebas.md).

## Decisiones que conviene entender

- **PostgreSQL manda.** Una asignación solo existe si PostgreSQL la acepta. MongoDB y Neo4j no pueden crear estado autoritativo; reciben proyecciones y conservan contenido nativo.
- **Cupo con bloqueo.** `fn_crear_asignacion` bloquea el proyecto con `SELECT ... FOR UPDATE` antes de contar ocupación. Dos solicitudes simultáneas por el último cupo producen un solo commit y un rechazo `RR001`.
- **Cierre no borra historial.** Seguimiento de manantiales está `CERRADO` y Lucía conserva su asignación `ACTIVA`. El cierre impide nuevas admisiones; no invalida lo vivido.
- **El grafo recomienda, no habilita.** La recomendación por competencias puede incluir proyectos cerrados; el backend filtra con PostgreSQL antes de ofrecer una asignación.
- **La identidad es una sola.** Los UUID de la semilla son idénticos en las tres bases; `check_consistency.py` falla si un nodo o documento apunta a una identidad inexistente.

## Evidencias

- [Bootstrap e idempotencia](docs/pruebas/evidencias/f4_bootstrap.md)
- [PostgreSQL](docs/pruebas/evidencias/f4_postgresql.md)
- [MongoDB](docs/pruebas/evidencias/f4_documental.md)
- [Neo4j](docs/pruebas/evidencias/f4_grafo.md)
- [Suite de pruebas](docs/pruebas/evidencias/f4_pruebas.md)

## Siguiente

F5 define el catálogo de operaciones y las consultas integradas. F6 implementa API, autenticación, CRUD por base, outbox y UI Vue. F7 ejecuta E2E, falla parcial, rendimiento, documentación final y auditoría.
