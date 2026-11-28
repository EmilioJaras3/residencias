from __future__ import annotations

from backend.db import mongo_db


def get_expediente(pg_id: str) -> dict | None:
    doc = mongo_db().expediente.find_one({"pg_id": pg_id}, {"_id": 0})
    return doc


def create_expediente(pg_id: str) -> dict:
    doc = {"schema_version": 1, "pg_id": pg_id, "reportes": []}
    mongo_db().expediente.update_one({"pg_id": pg_id}, {"$setOnInsert": doc}, upsert=True)
    return get_expediente(pg_id) or doc


def add_reporte(pg_id: str, reporte: dict) -> dict | None:
    # No upsert: concurrent writers decide month uniqueness on the same
    # existing document, without colliding with pg_id's unique index.
    result = mongo_db().expediente.update_one(
        {
            "pg_id": pg_id,
            "$nor": [
                {"reportes.periodo": reporte["periodo"]},
                {"reportes.id_reporte": reporte["id_reporte"]},
            ],
        },
        {"$push": {"reportes": reporte}},
        upsert=False,
    )
    if result.modified_count != 1:
        return None
    return get_expediente(pg_id)


def remove_reporte(pg_id: str, id_reporte: str) -> dict | None:
    mongo_db().expediente.update_one(
        {"pg_id": pg_id}, {"$pull": {"reportes": {"id_reporte": id_reporte}}}
    )
    return get_expediente(pg_id)


def update_respuesta(pg_id: str, id_reporte: str, id_evaluacion: str, codigo: str, valor) -> dict | None:
    mongo_db().expediente.update_one(
        {"pg_id": pg_id, "reportes.id_reporte": id_reporte, "reportes.evaluaciones.id_evaluacion": id_evaluacion},
        {"$set": {"reportes.$[r].evaluaciones.$[e].respuestas.$[x].valor": valor}},
        array_filters=[
            {"r.id_reporte": id_reporte},
            {"e.id_evaluacion": id_evaluacion},
            {"x.codigo_criterio": codigo},
        ],
    )
    return get_expediente(pg_id)


def list_expedientes() -> list[dict]:
    return list(mongo_db().expediente.find({}, {"_id": 0}))


def get_rubrica(empresa_id: str, carrera_id: str, version: int) -> dict | None:
    doc = mongo_db().catalogo_rubricas.find_one(
        {
            "pg_id": empresa_id,
            "versiones": {"$elemMatch": {"carrera_id": carrera_id, "version_rubrica": version}},
        },
        {"_id": 0, "versiones.$": 1},
    )
    if not doc:
        return None
    versiones = doc.get("versiones", [])
    return versiones[0] if versiones else None


def list_rubricas(empresa_id: str) -> dict | None:
    return mongo_db().catalogo_rubricas.find_one({"pg_id": empresa_id}, {"_id": 0})


def all_rubrica_refs() -> set[tuple[str, str, int]]:
    refs = set()
    for doc in mongo_db().catalogo_rubricas.find({}, {"_id": 0}):
        for v in doc.get("versiones", []):
            refs.add((doc["pg_id"], v["carrera_id"], v["version_rubrica"]))
    return refs


def all_expediente_pg_ids() -> set[str]:
    return {d["pg_id"] for d in mongo_db().expediente.find({}, {"pg_id": 1, "_id": 0})}

