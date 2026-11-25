# F2 — Cotejo documental de E2

24 de noviembre de 2026 · RedResidencias UPCH. Esta revisión no ejecuta operaciones contra las bases.

| Guía §7.2 | Evidencia de diseño |
|---|---|
| Modelo conceptual común | Entidades, 18 relaciones y multiplicidades revisadas en texto. Se cotejaron los símbolos con la [notación ER de Mermaid](https://mermaid.js.org/syntax/entityRelationshipDiagram.html#relationship-syntax); no se renderizó el diagrama. |
| Modelo relacional | Ocho tablas, identidad tipada, PK y FK, cardinalidades, cupo y unicidad parcial. Cada índice se vincula con una consulta o restricción. |
| Modelo documental | Dos colecciones, reportes y evaluaciones anidados, referencias de identidad y de rúbrica, `schema_version`, validadores de diseño y ejemplos con un rechazo reproducible. |
| Modelo de grafo | Seis etiquetas y cinco relaciones dirigidas; propiedad explícita de las cuatro aristas propias y de `OFRECE_PROYECTO`. |
| Coherencia entre modelos | Diccionario, matriz de fuentes de verdad y doce reglas. Las referencias externas usan UUID oficiales y no se confunden con restricciones nativas entre motores. |

## Recorrido documental de E1

| Caso | Resultado esperado; no ejecutado |
|---|---|
| R-01 | De dos admisiones elegibles para la última plaza, se confirma una. Un fallo independiente antes del commit no deja asignación activa ni consume cupo. |
| D-01 | El expediente agrupa reportes mensuales y evaluaciones que referencian versiones inmutables de rúbrica. Una respuesta sin `valor` se rechaza estructuralmente; un segundo JSON Schema, derivado de la variante, verifica tipos y criterios requeridos. |
| G-01 | Se recomiendan proyectos por coincidencia de competencias. La ruta mínima dirigida hacia una empresa recorre contactos por egresados, no `OFRECE_PROYECTO`. La afinidad entre pares no se guarda como arista. |
| I-01 | El perfil reúne datos oficiales, expediente aplicable y resultados de grafo. Ausencia confirmada, fuente indisponible, proyección incompleta y ausencia de asignación activa no son equivalentes. |

## Verificación local reproducible

Desde la raíz del repositorio, con Python y `jsonschema` previamente disponibles. La proyección local aproxima tipos BSON: verifica estructura y referencias dentro de los ejemplos, no restricciones entre motores.

```powershell
$env:PYTHONIOENCODING='utf-8'
@'
import json, re
from pathlib import Path
from jsonschema import Draft4Validator

doc = Path("docs/modelos/documental.md").read_text(encoding="utf-8")
blocks = [json.loads(s) for s in re.findall(r"^```json[^\n]*\n(.*?)^```", doc, re.M | re.S)]
assert len(blocks) == 5, f"Expected five JSON blocks, got {len(blocks)}"
exp_schema, cat_schema, catalog, valid, invalid = blocks
types = {"object": "object", "array": "array", "string": "string",
         "int": "integer", "long": "integer", "double": "number",
         "bool": "boolean", "objectId": "string"}

def project(node):
    if isinstance(node, list):
        return [project(item) for item in node]
    if not isinstance(node, dict):
        return node
    out = {}
    for key, value in node.items():
        if key == "bsonType":
            values = value if isinstance(value, list) else [value]
            projected = list(dict.fromkeys(types[item] for item in values))
            out["type"] = projected if len(projected) > 1 else projected[0]
        else:
            out[key] = project(value)
    return out

new_exp = project(exp_schema["$jsonSchema"])
new_cat = project(cat_schema["$jsonSchema"])
for name, schema, instance in [("expediente", new_exp, valid), ("catalogo_rubricas", new_cat, catalog)]:
    Draft4Validator.check_schema(schema)
    Draft4Validator(schema).validate(instance)
    print(f"{name}: ejemplo valido")
errors = list(Draft4Validator(new_exp).iter_errors(invalid))
assert len(errors) == 1 and errors[0].validator == "required" and "'valor'" in errors[0].message, [err.message for err in errors]
print("expediente invalido:", "/".join(map(str,errors[0].path)), "-", errors[0].message)

assert not {"estudiante_id", "proyecto_residencia_id", "empresa_id", "carrera_id"} & set(valid)
for report in valid["reportes"]:
    for evaluation in report["evaluaciones"]:
        key = evaluation["rubrica_ref"]
        assert key["empresa_id"] == catalog["pg_id"]
        version, = [v for v in catalog["versiones"] if (v["carrera_id"],v["version_rubrica"]) == (key["carrera_id"],key["version_rubrica"])]
        expected_codes = {c["codigo_criterio"] for c in version["criterios"]}
        required_codes = {c["codigo_criterio"] for c in version["criterios"] if c.get("obligatorio",False)}
        answered = [r["codigo_criterio"] for r in evaluation["respuestas"]]
        assert len(set(answered)) == len(answered) and required_codes <= set(answered) <= expected_codes
        variant_types = {"texto": "string", "numero": "number", "booleano": "boolean"}
        variant = Draft4Validator({
            "type": "object",
            "properties": {c["codigo_criterio"]: {"type": variant_types[c["tipo_respuesta"]]}
                           for c in version["criterios"]},
            "required": sorted(required_codes),
            "additionalProperties": False,
        })
        values = {r["codigo_criterio"]: r["valor"] for r in evaluation["respuestas"]}
        variant.validate(values)
        missing = {k: v for k, v in values.items() if k != "seguridad_campo"}
        wrong_type = dict(values, seguridad_campo="sí")
        assert [e.validator for e in variant.iter_errors(missing)] == ["required"]
        assert [e.validator for e in variant.iter_errors(wrong_type)] == ["type"]
print("variante D-01: acepta respuestas completas; rechaza criterio ausente o con tipo incorrecto")
print("ejemplo valido: referencia a rubrica existente en el ejemplo, sin criterios repetidos")
print("alcance: proyeccion estructural local; no se conecto a MongoDB ni a PostgreSQL")

root = Path("docs/modelos")
def get(name):
    return (root / (name + ".md")).read_text(encoding="utf-8")
def rows(table):
    return re.findall(r"^\| \x60([A-Za-z_]+)\x60 \|", table, re.M)
rel = get("relacional").split("## Cardinalidades")[0]
assert rows(rel) == ["identidad","carrera","estudiante","asesor","empresa","proyecto_residencia","asignacion","competencia"]
print("relacional: 8 tablas")
graph = get("grafo")
labels = rows(graph.split("## Relaciones dirigidas")[0])
edges = rows(graph.split("## Relaciones dirigidas")[1].split("## Recomendación")[0])
assert labels == ["entidad","estudiante","egresado","proyecto_residencia","empresa","competencia"]
assert edges == ["TIENE_COMPETENCIA","REQUIERE_COMPETENCIA","CONOCE_EGRESADO","VINCULADO_A","OFRECE_PROYECTO"]
print("grafo: 6 etiquetas y 5 tipos de relacion")
erd = re.search(r"erDiagram\n(.*?)^\x60\x60\x60", get("conceptual"), re.M|re.S)[1]
pattern = re.compile(r"[A-Z_]+ (\|\||\|o|\}o|\}\|)(--|\.\.)(\|\||o\||o\{|\|\{) [A-Z_]+ : [a-z_]+")
assert all(pattern.fullmatch(line.strip()) for line in erd.splitlines())
assert "ASESOR |o..o{ ASIGNACION" in erd and "ASIGNACION ||--o| EXPEDIENTE" in erd
assert len(erd.splitlines()) == 18
print("conceptual: 18 relaciones verificadas en texto")
rules = get("reglas_dominio")
assert re.findall(r"^\| \*\*(RD-\d\d)", rules, re.M) == [f"RD-{i:02}" for i in range(1,13)]
for case in ("R-01","D-01","G-01","I-01"):
    assert case in rules and case in get("conceptual") and case in Path("docs/propuesta.md").read_text(encoding="utf-8")
print("reglas: RD-01 a RD-12; cuatro casos trazados")
'@ | python -
```

Salida observada (código 0):

```text
expediente: ejemplo valido
catalogo_rubricas: ejemplo valido
expediente invalido: reportes/0/evaluaciones/0/respuestas/0 - 'valor' is a required property
variante D-01: acepta respuestas completas; rechaza criterio ausente o con tipo incorrecto
ejemplo valido: referencia a rubrica existente en el ejemplo, sin criterios repetidos
alcance: proyeccion estructural local; no se conecto a MongoDB ni a PostgreSQL
relacional: 8 tablas
grafo: 6 etiquetas y 5 tipos de relacion
conceptual: 18 relaciones verificadas en texto
reglas: RD-01 a RD-12; cuatro casos trazados
```

## Comprobación de cambios

```powershell
git diff --check
git diff --cached --check
```

Ambas comprobaciones devolvieron código 0, sin salida. Solo se prepararon cambios de documentación, plan y seguimiento de F2.

## Revisión independiente

El primer cotejo detectó que el esquema genérico no validaba los criterios requeridos por cada variante, como exige D-01. Se documentó un segundo JSON Schema derivado de la versión de rúbrica y se comprobó localmente con una respuesta válida, una omisión y un tipo incorrecto. La revisión acotada confirmó la corrección y verificó también que `tipo` no admite nulos y que una búsqueda de grafo inconclusa no significa «sin ruta».

**No ejecutado (fuera de F2):** DDL, consultas a motores, validadores aplicados a MongoDB, semillas, pruebas de ejecución de los casos, compilación o cambios en Docker. No se inició F3. La equivalencia de `/docs` con la interfaz de §§7.7–8 sigue pendiente.
