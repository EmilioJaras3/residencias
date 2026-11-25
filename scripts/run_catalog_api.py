#!/usr/bin/env python3
"""Catálogo ejecutado contra la API (F7)."""

from __future__ import annotations

import json
import time
import uuid
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
BASE = "http://127.0.0.1:8001"
PASSWORD = "RedResidencias2026!"


def main() -> int:
    client = httpx.Client(base_url=BASE, timeout=30)
    r = client.post("/api/auth/login", json={"username": "coordinacion@redresidencias.upch", "password": PASSWORD})
    r.raise_for_status()
    csrf = r.json()["csrf_token"]
    headers = {"X-CSRF-Token": csrf}

    results = []

    # clean leftover catalog students from previous runs
    try:
        for s in client.get("/api/students").json():
            if str(s.get("matricula", "")).startswith("APICAT"):
                client.delete(f"/api/students/{s['id']}", headers=headers)
    except Exception:  # noqa: BLE001
        pass

    def call(code, name, method, path, body=None):
        start = time.perf_counter()
        try:
            resp = client.request(method, path, headers=headers, json=body)
            elapsed = (time.perf_counter() - start) * 1000
            ok = resp.status_code < 400
            detail = resp.json() if resp.headers.get("content-type", "").startswith("application/json") else resp.text
            results.append({"code": code, "name": name, "method": method, "path": path, "status": resp.status_code, "ok": ok, "elapsed_ms": round(elapsed, 2), "detail": detail if not ok else "OK"})
        except Exception as exc:  # noqa: BLE001
            results.append({"code": code, "name": name, "method": method, "path": path, "status": 0, "ok": False, "elapsed_ms": 0, "detail": str(exc)})

    call("API-01", "health", "GET", "/api/health")
    call("API-02", "listar estudiantes", "GET", "/api/students")
    call("API-03", "listar proyectos", "GET", "/api/projects")

    # crear estudiante
    call("API-04", "leer estudiante existente", "GET", "/api/students/10000000-0000-4000-8000-000000000201")

    call("API-05", "recomendación", "GET", "/api/graph/recommendations/10000000-0000-4000-8000-000000000202")
    call("API-06", "ruta de contacto", "GET", "/api/graph/contact-route?student_id=10000000-0000-4000-8000-000000000202&company_id=10000000-0000-4000-8000-000000000402")
    call("API-07", "expediente", "GET", "/api/expedientes/10000000-0000-4000-8000-000000000701")
    call("API-08", "diff outbox", "GET", "/api/outbox/diff")
    call("API-09", "run outbox", "POST", "/api/outbox/run")
    call("API-10", "reconcile", "POST", "/api/outbox/reconcile")

    output = ROOT / "docs" / "pruebas" / "evidencias" / "f7_catalogo_api.json"
    output.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    ok = sum(1 for r in results if r["ok"])
    print(f"API catálogo: {ok}/{len(results)} OK")
    return 0 if ok == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
