from __future__ import annotations

from backend.repositories import graph as graph_repository
from backend.repositories import relational as relational_repository


class GraphServiceError(Exception):
    """Safe service failure that the HTTP adapter can map to its contract."""


class GraphNotFound(GraphServiceError):
    pass


class GraphUnavailable(GraphServiceError):
    pass


def recommendations(student_id: str) -> list[dict]:
    try:
        student = relational_repository.get_estudiante(student_id)
        if student is None:
            raise GraphNotFound("student not found")
        if student.get("estado") != "ACTIVO":
            return []
        if not graph_repository.entity_present("estudiante", student_id):
            raise GraphUnavailable("recommendation graph unavailable")

        result = []
        for recommendation in graph_repository.recommend_projects(student_id):
            project = relational_repository.get_proyecto(recommendation["proyecto_id"])
            if project is not None and project.get("estado") == "ABIERTO":
                result.append({**recommendation, "proyecto": project})
        return result
    except GraphServiceError:
        raise
    except Exception as exc:
        raise GraphUnavailable("recommendation data unavailable") from exc


def contact_route(student_id: str, company_id: str) -> dict:
    try:
        if relational_repository.get_estudiante(student_id) is None or relational_repository.get_empresa(company_id) is None:
            raise GraphNotFound("contact endpoint not found")
        if not graph_repository.entity_present("estudiante", student_id) or not graph_repository.entity_present("empresa", company_id):
            raise GraphUnavailable("contact graph unavailable")
        return graph_repository.contact_route(student_id, company_id)
    except GraphServiceError:
        raise
    except Exception as exc:
        raise GraphUnavailable("contact graph unavailable") from exc
