#!/usr/bin/env python3
"""Run semantic API smoke checks against a seeded local application."""

from __future__ import annotations

import json
import os
import platform
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
BASE = f"http://127.0.0.1:{os.environ.get('API_PORT', '8001')}"
USERNAME = os.environ.get("CATALOG_USERNAME", "coordinacion@redresidencias.upch")
STUDENT_USERNAME = os.environ.get("CATALOG_STUDENT_USERNAME", "mateo@redresidencias.upch")
EXPEDIENTE_USERNAME = os.environ.get("CATALOG_EXPEDIENTE_USERNAME", "lucia@redresidencias.upch")
PASSWORD = os.environ.get("SEED_PASSWORD")


def evidence_provenance(*, method: str, requests: int = 1, concurrency: int = 1) -> dict[str, Any]:
    """Return safe, non-secret context shared by generated evidence rows."""
    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        commit = None
    return {
        "captured_at_utc": datetime.now(timezone.utc).isoformat(),
        "commit": commit,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "method": method,
        "requests": requests,
        "concurrency": concurrency,
        "secrets_or_environment_values_recorded": False,
    }


def evidence_output() -> Path:
    """Preserve committed historical JSON by using a timestamped sibling."""
    directory = ROOT / "docs" / "pruebas" / "evidencias"
    output = directory / "f7_catalogo_api.json"
    if output.exists():
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        output = directory / f"f7_catalogo_api_{stamp}.json"
    return output


def validate_response(code: str, status: int, payload: Any) -> tuple[bool, str]:
    """Validate status and useful response semantics, not merely 2xx/3xx."""
    if status != 200:
        return False, f"expected HTTP 200, received {status}"
    if code == "API-01":
        valid = isinstance(payload, dict) and payload.get("status") == "ok" and all(payload.get(k) is True for k in ("postgres", "mongo", "neo4j")) and isinstance(payload.get("pending_outbox"), int)
        return valid, "healthy engines" if valid else "health is degraded or its schema is incomplete"
    if code in {"API-02", "API-03"}:
        valid = isinstance(payload, list) and bool(payload) and all(isinstance(row, dict) and row.get("id") for row in payload)
        return valid, "seeded record list" if valid else "expected a non-empty array with record IDs"
    if code == "API-05":
        valid = isinstance(payload, list) and bool(payload) and all(isinstance(row, dict) and row.get("proyecto_id") and isinstance(row.get("coincidencias"), int) and isinstance(row.get("competencias"), list) for row in payload)
        return valid, "seeded recommendations" if valid else "recommendations are empty or malformed"
    if code == "API-04":
        valid = isinstance(payload, dict) and payload.get("id") == "10000000-0000-4000-8000-000000000201" and bool(payload.get("matricula"))
        return valid, "expected seeded student" if valid else "student identity or matrícula is missing"
    if code == "API-06":
        valid = isinstance(payload, dict) and isinstance(payload.get("nodos"), list) and isinstance(payload.get("existe"), bool) and (payload.get("saltos") is None or isinstance(payload.get("saltos"), int))
        return valid, "contact route contract" if valid else "route response is missing nodos/existe/saltos"
    if code == "API-07":
        valid = isinstance(payload, dict) and payload.get("pg_id") == "10000000-0000-4000-8000-000000000701" and isinstance(payload.get("reportes"), list)
        return valid, "expected seeded expediente" if valid else "expediente identity/reportes are missing"
    if code == "API-08":
        valid = isinstance(payload, dict) and isinstance(payload.get("ok"), bool) and isinstance(payload.get("missing_in_derived"), list) and isinstance(payload.get("extra_in_derived"), list) and payload.get("ok") is True
        return valid, "aligned derived state" if valid else "diff is incomplete or reports inconsistency"
    if code == "API-09":
        valid = isinstance(payload, dict) and all(isinstance(payload.get(k), int) and payload[k] >= 0 for k in ("processed", "failed", "considered")) and payload.get("failed") == 0
        return valid, "dispatcher completed without failures" if valid else "dispatcher schema is invalid or reports failures"
    if code == "API-10":
        diff = payload.get("diff_after") if isinstance(payload, dict) else None
        valid = isinstance(payload, dict) and isinstance(payload.get("repaired"), int) and isinstance(diff, dict) and diff.get("ok") is True
        return valid, "reconciliation left a clean diff" if valid else "reconciliation failed or left degraded state"
    return False, "no response contract registered"


def main() -> int:
    if not PASSWORD:
        raise SystemExit("Set SEED_PASSWORD in .env before running the API catalog.")
    def authenticated_client(username: str) -> tuple[httpx.Client, dict[str, str]]:
        actor = httpx.Client(base_url=BASE, timeout=30)
        response = actor.post("/api/auth/login", json={"username": username, "password": PASSWORD})
        payload = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
        if response.status_code != 200 or not isinstance(payload, dict) or not payload.get("csrf_token"):
            actor.close()
            raise SystemExit(f"Login failed for a seeded catalog role with HTTP {response.status_code}; response body omitted.")
        return actor, {"X-CSRF-Token": payload["csrf_token"]}

    client, headers = authenticated_client(USERNAME)
    student_client, student_headers = authenticated_client(STUDENT_USERNAME)
    expediente_client, expediente_headers = authenticated_client(EXPEDIENTE_USERNAME)
    results = []

    # Clean leftover catalog students from previous runs; never log config or credentials.
    try:
        listed = client.get("/api/students", headers=headers)
        if listed.status_code == 200 and isinstance(listed.json(), list):
            for student in listed.json():
                if str(student.get("matricula", "")).startswith("APICAT"):
                    client.delete(f"/api/students/{student['id']}", headers=headers)
    except (httpx.HTTPError, ValueError, KeyError):
        pass

    def call(code: str, name: str, method: str, path: str, body: dict | None = None) -> None:
        actor, actor_headers = (student_client, student_headers) if code in {"API-05", "API-06"} else (expediente_client, expediente_headers) if code == "API-07" else (client, headers)
        start = time.perf_counter()
        try:
            response = actor.request(method, path, headers=actor_headers, json=body)
            elapsed = (time.perf_counter() - start) * 1000
            try:
                payload = response.json()
            except ValueError:
                payload = None
            ok, reason = validate_response(code, response.status_code, payload)
            results.append({"code": code, "name": name, "method": method, "path": path, "status": response.status_code, "ok": ok, "elapsed_ms": round(elapsed, 2), "detail": reason if not ok else "OK", "provenance": evidence_provenance(method=f"{method} {path}")})
        except httpx.HTTPError as exc:
            results.append({"code": code, "name": name, "method": method, "path": path, "status": 0, "ok": False, "elapsed_ms": 0, "detail": type(exc).__name__, "provenance": evidence_provenance(method=f"{method} {path}")})

    calls = [
        ("API-01", "health", "GET", "/api/health"),
        ("API-02", "listar estudiantes", "GET", "/api/students"),
        ("API-03", "listar proyectos", "GET", "/api/projects"),
        ("API-04", "leer estudiante existente", "GET", "/api/students/10000000-0000-4000-8000-000000000201"),
        ("API-05", "recomendación", "GET", "/api/graph/recommendations/10000000-0000-4000-8000-000000000202"),
        ("API-06", "ruta de contacto", "GET", "/api/graph/contact-route?student_id=10000000-0000-4000-8000-000000000202&company_id=10000000-0000-4000-8000-000000000402"),
        ("API-07", "expediente", "GET", "/api/expedientes/10000000-0000-4000-8000-000000000701"),
        ("API-08", "diff outbox", "GET", "/api/outbox/diff"),
        ("API-09", "run outbox", "POST", "/api/outbox/run"),
        ("API-10", "reconcile", "POST", "/api/outbox/reconcile"),
    ]
    for code, name, method, path in calls:
        call(code, name, method, path)

    output = evidence_output()
    output.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    ok = sum(1 for result in results if result["ok"])
    print(f"API catalog: {ok}/{len(results)} semantic checks OK")
    client.close()
    student_client.close()
    expediente_client.close()
    return 0 if ok == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
