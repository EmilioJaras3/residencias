from __future__ import annotations

from datetime import date
from typing import Any, Literal

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    username: str
    password: str


class UserOut(BaseModel):
    id: str
    username: str
    rol: str
    estudiante_id: str | None = None
    asesor_id: str | None = None


class LoginResponse(BaseModel):
    user: UserOut
    csrf_token: str


class StudentIn(BaseModel):
    matricula: str
    nombre: str
    carrera_id: str
    estado: Literal["ACTIVO", "EGRESADO"] = "ACTIVO"


class StudentPatch(BaseModel):
    nombre: str | None = None
    carrera_id: str | None = None
    estado: Literal["ACTIVO", "EGRESADO"] | None = None


class AdvisorIn(BaseModel):
    nombre: str
    tipo_asesor: Literal["ACADEMICO", "EMPRESARIAL"]
    empresa_id: str | None = None


class CompanyIn(BaseModel):
    nombre: str
    activa: bool = True


class ProjectIn(BaseModel):
    nombre: str
    modalidad: Literal["RESIDENCIA", "SERVICIO_SOCIAL"]
    cupo: int = Field(gt=0)
    empresa_id: str
    estado: Literal["ABIERTO", "CERRADO"] = "ABIERTO"


class ProjectPatch(BaseModel):
    nombre: str | None = None
    modalidad: Literal["RESIDENCIA", "SERVICIO_SOCIAL"] | None = None
    cupo: int | None = Field(default=None, gt=0)
    empresa_id: str | None = None
    estado: Literal["ABIERTO", "CERRADO"] | None = None


class AssignmentCreate(BaseModel):
    estudiante_id: str
    proyecto_id: str
    asesor_academico_id: str
    asesor_empresa_id: str | None = None


class AssignmentStatePatch(BaseModel):
    estado: Literal["ACTIVA", "FINALIZADA", "CANCELADA"]


class ReportIn(BaseModel):
    id_reporte: str = Field(min_length=1)
    periodo: str = Field(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")
    contenido: dict[str, Any] = Field(default_factory=dict)
    evaluaciones: list[dict[str, Any]] = Field(default_factory=list)


class ResponseUpdateIn(BaseModel):
    id_reporte: str = Field(min_length=1)
    id_evaluacion: str = Field(min_length=1)
    codigo_criterio: str = Field(min_length=1)
    valor: Any


class EvaluationIn(BaseModel):
    id_evaluacion: str
    asesor_id: str
    rubrica_ref: dict[str, Any]
    respuestas: list[dict[str, Any]]


class OutboxEventOut(BaseModel):
    id: str
    event_type: str
    aggregate_type: str
    aggregate_id: str
    status: str
    attempts: int
    last_error: str | None = None
    available_at: str
    created_at: str
    processed_at: str | None = None


class DiffItem(BaseModel):
    source: str
    entity: str
    id: str
    issue: str


class DiffResult(BaseModel):
    missing_in_derived: list[DiffItem] = Field(default_factory=list)
    extra_in_derived: list[DiffItem] = Field(default_factory=list)
    ok: bool


class HealthOut(BaseModel):
    status: str
    postgres: bool
    mongo: bool
    neo4j: bool
    pending_outbox: int | None

