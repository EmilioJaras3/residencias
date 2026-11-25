# F1 — Cotejo documental de E1

24 de noviembre de 2026 · RedResidencias UPCH. Esta evidencia corresponde a la revisión de la propuesta, no a la ejecución de los casos sintéticos.

| Guía | Qué se comprobó en el documento |
|---|---|
| §4.1 | Ocho apartados: nombre, problema, usuarios, objetivo, alcance, operaciones, datos y justificación; se separan exclusiones del proyecto de los límites de F1. |
| §4.2 | Casos con entrada, resultado esperado y borde: cupo, expediente, grafo y perfil integrado. Se indica qué capacidad se pierde sin cada motor. |
| §5.1 | Matriz preliminar de datos, estructura conceptual, operaciones, reglas y evidencia prevista; la identidad y el estado oficiales se separan de contenido y relaciones propios. |
| §7.1 | La ficha se centra en residencias y servicio social e identifica usuarios, acciones prioritarias y ejemplos de uso de los tres modelos. |
| §§7.7–8 | La equivalencia entre la demostración propuesta con OpenAPI y la interfaz funcional solicitada queda pendiente; F1 no afirma que se haya resuelto. |

## Comprobación de estructura

```powershell
Select-String -LiteralPath docs/propuesta.md -Pattern '^## [1-8]\. ','^### Caso [RDGI]-01 ' | ForEach-Object {$_.Line}
```

```text
## 1. Nombre
## 2. Problema
## 3. Usuarios
## 4. Objetivo
## 5. Alcance
## 6. Operaciones
### Caso R-01 — Última plaza para dos estudiantes
### Caso D-01 — Expediente con rúbrica variable
### Caso G-01 — Proyectos compatibles y ruta de contacto
### Caso I-01 — Perfil integrado de estudiante
## 7. Datos necesarios
## 8. Justificación
```

## Comprobación de cambios

```powershell
git diff --check
git diff --cached --check
git diff --cached --name-only
```

Los dos comandos de comprobación de diferencias devolvieron código 0 sin salida. Archivos comprobados antes de crear esta evidencia:

```text
docs/estado.md
docs/propuesta.md
docs/supuestos.md
implementation_plan.md
task.md
walkthrough.md
```

## Revisión independiente

La revisión detectó dos requisitos que debían quedar explícitos: como máximo una asignación activa por estudiante, sin excepciones implícitas, y reportes mensuales con validación documental prevista mediante JSON Schema. Se corrigieron y se volvió a comprobar la versión preparada. La revisión acotada aprobó ambas correcciones; `git diff --cached --check` volvió a devolver código 0.

**No ejecutado (fuera de F1):** pruebas de bases, operaciones de negocio e integración. No se inició F2.
