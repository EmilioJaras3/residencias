#!/usr/bin/env python3
"""Reproduce una falla parcial solo en un proyecto Compose aislado."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

import httpx
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
AUDIT_PROJECT = re.compile(r"redresidencias-audit-[a-z0-9][a-z0-9_-]*")


def audit_project_name() -> str:
    project = os.environ.get("COMPOSE_PROJECT_NAME", "")
    if not AUDIT_PROJECT.fullmatch(project):
        raise ValueError("COMPOSE_PROJECT_NAME debe nombrar un entorno redresidencias-audit-<id> aislado.")
    return project


def compose(project: str, *args: str) -> None:
    subprocess.run(
        ["docker", "compose", "--project-name", project, "--file", "docker-compose.yml", "--env-file", ".env", *args],
        cwd=ROOT,
        check=True,
    )


def offer_is_missing(diff: dict, project_id: str) -> bool:
    return diff.get("neo4j_available") is True and any(
        item.get("source") == "neo4j"
        and item.get("entity") == "OFRECE_PROYECTO"
        and item.get("id") == project_id
        for item in diff.get("missing_in_derived", [])
    )


def wait_for_graph(client: httpx.Client, available: bool, timeout: int = 120) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            response = client.get("/api/health", timeout=5)
            if response.is_success and response.json().get("neo4j") is available:
                return
        except (httpx.RequestError, ValueError):
            pass
        time.sleep(2)
    raise RuntimeError(f"Neo4j no alcanzó el estado de disponibilidad esperado: {available}.")


def fetch_diff(client: httpx.Client) -> dict:
    response = client.get("/api/outbox/diff")
    response.raise_for_status()
    return response.json()


def run_scenario(client: httpx.Client, project: str) -> dict:
    wait_for_graph(client, True)
    initial = fetch_diff(client)
    if initial.get("ok") is not True:
        raise RuntimeError("La prueba requiere un entorno aislado inicialmente coherente.")

    graph_stopped = False
    project_id = None
    try:
        graph_stopped = True
        compose(project, "stop", "neo4j")
        wait_for_graph(client, False)
        response = client.post(
            "/api/projects",
            json={
                "nombre": f"Proyecto de prueba {uuid.uuid4().hex[:8]}",
                "modalidad": "RESIDENCIA",
                "cupo": 1,
                "empresa_id": "10000000-0000-4000-8000-000000000401",
                "estado": "ABIERTO",
            },
        )
        response.raise_for_status()
        write = response.json()
        project_id = write["id"]
        if write.get("operation_status") != "partial" or write.get("projection_status") != "pending":
            raise RuntimeError("La API no informó que el cambio confirmado tenía una proyección pendiente.")

        outage = fetch_diff(client)
        if outage.get("neo4j_available") is not False or outage.get("ok") is not False:
            raise RuntimeError("El diff no distinguió la indisponibilidad de Neo4j.")

        compose(project, "start", "neo4j")
        wait_for_graph(client, True)
        graph_stopped = False
        before_repair = fetch_diff(client)
        if not offer_is_missing(before_repair, project_id):
            raise RuntimeError("Con Neo4j disponible, el diff no identificó la arista del proyecto de prueba.")

        reconciliation = client.post("/api/outbox/reconcile")
        reconciliation.raise_for_status()
        after_repair = fetch_diff(client)
        if after_repair.get("ok") is not True:
            raise RuntimeError("La reconciliación no dejó el entorno coherente.")

        return {
            "project_id": project_id,
            "initial_diff": initial,
            "write": {
                "http_status": response.status_code,
                "operation_status": write["operation_status"],
                "projection_status": write["projection_status"],
            },
            "outage_diff": outage,
            "diff_before_repair": before_repair,
            "diff_after_repair": after_repair,
            "reconciliation": reconciliation.json(),
        }
    finally:
        if graph_stopped:
            compose(project, "start", "neo4j")
            wait_for_graph(client, True)
        if project_id is not None:
            client.delete(f"/api/projects/{project_id}").raise_for_status()
            client.post("/api/outbox/run").raise_for_status()
            if fetch_diff(client).get("ok") is not True:
                raise RuntimeError("La limpieza de la prueba no dejó el entorno coherente.")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Detiene y recupera Neo4j únicamente en un proyecto Compose de auditoría aislado."
    )
    parser.add_argument("--output", type=Path, help="Ruta opcional de la evidencia; por defecto se imprime en stdout.")
    args = parser.parse_args()
    load_dotenv(ROOT / ".env")
    try:
        project = audit_project_name()
        port = int(os.environ["API_PORT"])
        password = os.environ["SEED_PASSWORD"]
        if port == 8001 or not 1 <= port <= 65535 or not password:
            raise ValueError("Configurá un API_PORT distinto al de desarrollo y un SEED_PASSWORD de prueba.")
    except (ValueError, KeyError) as exc:
        parser.error(str(exc))

    with httpx.Client(base_url=f"http://127.0.0.1:{port}", timeout=30) as client:
        login = client.post(
            "/api/auth/login",
            json={"username": "coordinacion@redresidencias.upch", "password": password},
        )
        login.raise_for_status()
        client.headers["X-CSRF-Token"] = login.json()["csrf_token"]
        evidence = run_scenario(client, project)
    evidence.update(
        generated_at_utc=datetime.now(timezone.utc).isoformat(),
        revision=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        working_tree_dirty=bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip()),
        compose_project=project,
    )
    rendered = json.dumps(evidence, indent=2, ensure_ascii=False) + "\n"
    if args.output is not None:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
