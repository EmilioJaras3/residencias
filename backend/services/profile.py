from __future__ import annotations

from backend.repositories import document as document_repository
from backend.repositories import graph as graph_repository
from backend.repositories import relational as relational_repository
from backend.services.graph import GraphUnavailable, recommendations

_MAX_RECOMMENDATIONS = 10
_MAX_PEERS = 10
_MAX_COMPETENCIES = 10


def _empty_profile() -> dict:
    return {
        "operation_status": "partial",
        "postgresql": {"status": "unavailable", "data": {"student": None, "assignment": None, "project": None}},
        "mongodb": {"status": "unknown", "data": None},
        "neo4j": {"status": "unknown", "data": {"recommendations": [], "peers": []}},
    }


def _competency_names(competency_ids: set[str]) -> dict[str, str]:
    if not competency_ids:
        return {}
    placeholders = ", ".join(["%s"] * len(competency_ids))
    rows = relational_repository.fetch_all(
        f"SELECT id, nombre FROM competencia WHERE activa=TRUE AND id IN ({placeholders})",
        tuple(sorted(competency_ids)),
    )
    return {str(row["id"]): row["nombre"] for row in rows}


def _graph_view(student_id: str) -> dict:
    if not graph_repository.entity_present("estudiante", student_id):
        raise RuntimeError("student graph projection missing")

    recommended = recommendations(student_id)
    graph_peers = graph_repository.peers_with_shared_competencies(student_id)
    peer_ids = {str(peer["estudiante_id"]) for peer in graph_peers}
    peer_rows = []
    if peer_ids:
        placeholders = ", ".join(["%s"] * len(peer_ids))
        peer_rows = relational_repository.fetch_all(
            "SELECT id, nombre FROM estudiante "
            f"WHERE estado='ACTIVO' AND id IN ({placeholders}) ORDER BY nombre, id",
            tuple(sorted(peer_ids)),
        )

    competency_ids = {
        str(competency_id)
        for recommendation in recommended
        for competency_id in recommendation.get("competencias", [])
    }
    competency_ids.update(
        str(competency_id)
        for peer in graph_peers
        for competency_id in peer.get("competencias", [])
    )
    competency_names = _competency_names(competency_ids)

    projects = []
    seen_projects = set()
    for item in recommended:
        project = item.get("proyecto") or {}
        project_id = str(item.get("proyecto_id") or project.get("id") or "")
        if not project_id or project_id in seen_projects:
            continue
        seen_projects.add(project_id)
        labels = sorted({
            competency_names[cid]
            for cid in item.get("competencias", [])
            if str(cid) in competency_names
        })
        projects.append({
            "proyecto_id": project_id,
            "nombre": project.get("nombre"),
            "competencias": labels[:_MAX_COMPETENCIES],
            "coincidencias": int(item.get("coincidencias", 0)),
        })
    projects.sort(key=lambda item: (-item["coincidencias"], item["proyecto_id"]))

    peer_competencies = {
        str(peer["estudiante_id"]): {
            competency_names[str(cid)]
            for cid in peer.get("competencias", [])
            if str(cid) in competency_names
        }
        for peer in graph_peers
    }
    peers = []
    for peer in peer_rows:
        shared = sorted(peer_competencies.get(str(peer["id"]), set()))
        if shared:
            peers.append({"nombre": peer["nombre"], "competencias": shared[:_MAX_COMPETENCIES]})
    peers.sort(key=lambda item: (item["nombre"].casefold(), tuple(item["competencias"])))

    return {
        "recommendations": projects[:_MAX_RECOMMENDATIONS],
        "peers": peers[:_MAX_PEERS],
    }


def build_profile(student_id: str) -> dict:
    """Compose the authenticated student's profile without mutating any source."""
    response = _empty_profile()
    try:
        student = relational_repository.fetch_one(
            "SELECT id, matricula, nombre, carrera_id, estado FROM estudiante WHERE id=%s",
            (student_id,),
        )
        assignment_row = relational_repository.fetch_one(
            "SELECT a.id AS assignment_id, a.estado AS assignment_status, "
            "p.id AS project_id, p.nombre AS project_name, p.estado AS project_status "
            "FROM asignacion a JOIN proyecto_residencia p ON p.id=a.proyecto_id "
            "WHERE a.estudiante_id=%s AND a.estado='ACTIVA' "
            "ORDER BY a.fecha_asignacion DESC, a.id ASC LIMIT 1",
            (student_id,),
        ) if student else None
        assignment = None
        project = None
        if assignment_row:
            assignment = {"id": assignment_row["assignment_id"], "estado": assignment_row["assignment_status"]}
            project = {"id": assignment_row["project_id"], "nombre": assignment_row["project_name"], "estado": assignment_row["project_status"]}
        response["postgresql"] = {
            "status": "available" if student is not None else "absent_confirmed",
            "data": {"student": student, "assignment": assignment, "project": project},
        }
    except Exception:
        response["postgresql"] = {
            "status": "unavailable",
            "data": {"student": None, "assignment": None, "project": None},
        }
        response["mongodb"] = {"status": "unknown", "data": None}
        response["neo4j"] = {"status": "unknown", "data": {"recommendations": [], "peers": []}}
        return response

    assignment = response["postgresql"]["data"]["assignment"]
    if assignment is None:
        response["mongodb"] = {"status": "absent_confirmed", "data": None}
    else:
        try:
            expediente = document_repository.get_expediente(assignment["id"])
            response["mongodb"] = {
                "status": "available" if expediente is not None else "unknown",
                "data": expediente,
            }
        except Exception:
            response["mongodb"] = {"status": "unavailable", "data": None}

    student = response["postgresql"]["data"]["student"]
    if student is None:
        response["neo4j"] = {"status": "unknown", "data": {"recommendations": [], "peers": []}}
    elif student.get("estado") != "ACTIVO":
        response["neo4j"] = {"status": "absent_confirmed", "data": {"recommendations": [], "peers": []}}
    else:
        try:
            response["neo4j"] = {"status": "available", "data": _graph_view(student_id)}
        except Exception:
            response["neo4j"] = {"status": "unavailable", "data": {"recommendations": [], "peers": []}}

    response["operation_status"] = (
        "complete"
        if all(source["status"] in {"available", "absent_confirmed"} for source in (
            response["postgresql"], response["mongodb"], response["neo4j"]
        ))
        else "partial"
    )
    return response
