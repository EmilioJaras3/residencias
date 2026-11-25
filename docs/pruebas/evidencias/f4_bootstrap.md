# F4 — Evidencia de bootstrap, idempotencia y coherencia

25 de noviembre de 2026 · PostgreSQL 16.13, MongoDB 8.0.38, Neo4j 2026.10.2 · entorno local.

Todos los bloques son salida observada de comandos ejecutados. No se transcriben credenciales.

## Primera ejecución con reset

Comando:

```powershell
$env:PYTHONUTF8='1'
.\.venv\Scripts\python.exe scripts\bootstrap.py --reset
```

Salida (código 0):

```text
[1/6] Verificando salud de los tres motores...
      PostgreSQL, MongoDB y Neo4j responden.
[2/6] Reset solicitado: eliminando estructuras locales...
      PostgreSQL, MongoDB y Neo4j reiniciados.
[3/6] Aplicando esquema, índices, función y semilla relacional...
      Relacional listo.
[4/6] Aplicando validadores, índices y semilla documental...
      Documental listo.
[5/6] Aplicando restricciones y semilla de grafo...
      Grafo listo.
[6/6] Conteos de control...
      PostgreSQL identidad: 19
      PostgreSQL asignacion: 2
      MongoDB expediente: 2
      MongoDB catalogo_rubricas: 2
      Neo4j nodos: 12
      Neo4j relaciones: 17
Bootstrap completado.
```

## Segunda ejecución sin reset (idempotencia)

Comando:

```powershell
.\.venv\Scripts\python.exe scripts\bootstrap.py
```

Salida (código 0):

```text
[1/6] Verificando salud de los tres motores...
      PostgreSQL, MongoDB y Neo4j responden.
[2/6] Sin reset: se conservan datos existentes.
[3/6] Aplicando esquema, índices, función y semilla relacional...
      Relacional listo.
[4/6] Aplicando validadores, índices y semilla documental...
      Documental listo.
[5/6] Aplicando restricciones y semilla de grafo...
      Grafo listo.
[6/6] Conteos de control...
      PostgreSQL identidad: 19
      PostgreSQL asignacion: 2
      MongoDB expediente: 2
      MongoDB catalogo_rubricas: 2
      Neo4j nodos: 12
      Neo4j relaciones: 17
Bootstrap completado.
```

Los conteos son idénticos a la primera ejecución: las 19 identidades, 2 asignaciones, 2 expedientes, 2 catálogos, 12 nodos y 17 relaciones no se duplican.

## Verificación cruzada

Comando:

```powershell
.\.venv\Scripts\python.exe scripts\check_consistency.py
```

Salida (código 0):

```text
Conteos observados
  PostgreSQL identidad: 19
  PostgreSQL asignacion: 2
  MongoDB expediente: 2
  MongoDB catalogo_rubricas: 2
  Neo4j etiquetas: {'competencia': 4, 'egresado': 1, 'empresa': 2, 'entidad': 12, 'estudiante': 3, 'proyecto_residencia': 3}
  Neo4j relaciones: {'CONOCE_EGRESADO': 1, 'OFRECE_PROYECTO': 3, 'REQUIERE_COMPETENCIA': 6, 'TIENE_COMPETENCIA': 6, 'VINCULADO_A': 1}

OK: identificadores y proyecciones coherentes entre las tres bases.
```

## Verificaciones que cubre `check_consistency.py`

- Cada `expediente.pg_id` existe como asignación en PostgreSQL.
- Cada `catalogo_rubricas.pg_id` existe como empresa en PostgreSQL.
- Cada `asesor_id`, `empresa_id` y `carrera_id` referenciado en MongoDB existe en PostgreSQL.
- Cada `rubrica_ref` de una evaluación apunta a una versión publicada en `catalogo_rubricas`.
- Cada nodo `:entidad` de Neo4j existe en `identidad` de PostgreSQL.
- Cada arista `OFRECE_PROYECTO` coincide con la empresa dueña del proyecto en PostgreSQL.
- Las cinco relaciones tienen origen y destino compatibles con el modelo.
- No hay nodos sin etiqueta `entidad` o sin `id`.

**Resultado:** bootstrap reproducible, no destructivo por defecto, con reset explícito y coherencia de identificadores verificada.
