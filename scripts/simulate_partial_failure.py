#!/usr/bin/env python3
"""Simulación de falla parcial (F7).

Detiene Neo4j, crea un proyecto (el evento queda pendiente y el diff reporta
la arista faltante), reinicia Neo4j, ejecuta reconcile y verifica que el diff
quede limpio.
"""

from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
BASE = "http://127.0.0.1:8001"
PASSWORD = "RedResidencias2026!"


def compose(*args: str) -> None:
    subprocess.run(
        ["docker", "compose", "--project-name", "redresidencias-upch", "--file", "docker-compose.yml", "--env-file", ".env", *args],
        cwd=ROOT,
        check=True,
    )


def wait_health(timeout: int = 120) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            r = httpx.get(f"{BASE}/api/health", timeout=5)
            if r.status_code == 200 and r.json().get("neo4j"):
                return
        except Exception:  # noqa: BLE001
            pass
        time.sleep(2)
    raise RuntimeError("Neo4j no volvió a estar healthy")


def main() -> int:
    client = httpx.Client(base_url=BASE, timeout=30)
    login = client.post("/api/auth/login", json={"username": "coordinacion@redresidencias.upch", "password": PASSWORD})
    login.raise_for_status()
    csrf = login.json()["csrf_token"]
    headers = {"X-CSRF-Token": csrf}

    # 1. detener Neo4j
    print("[1] Deteniendo Neo4j...")
    compose("stop", "neo4j")
    time.sleep(3)

    # 2. crear proyecto (evento outbox queda pendiente; proyección Neo4j no se aplica)
    print("[2] Creando proyecto con Neo4j caído...")
    import uuid

    nombre = f"Proyecto falla parcial {uuid.uuid4().hex[:6]}"
    r = client.post(
        "/api/projects",
        json={
            "nombre": nombre,
            "modalidad": "RESIDENCIA",
            "cupo": 1,
            "empresa_id": "10000000-0000-4000-8000-000000000401",
            "estado": "ABIERTO",
        },
        headers=headers,
    )
    r.raise_for_status()
    project_id = r.json()["id"]
    print(f"    proyecto creado: {project_id}")

    # diff debe reportar la arista faltante
    diff1 = client.get("/api/outbox/diff", headers=headers).json()
    print(f"[3] diff con Neo4j caído: missing={len(diff1['missing_in_derived'])} extra={len(diff1['extra_in_derived'])}")

    # 3. reiniciar Neo4j
    print("[4] Reiniciando Neo4j...")
    compose("start", "neo4j")
    wait_health()
    time.sleep(10)
    print("    Neo4j healthy.")

    # 4. reconcile
    print("[5] Reconciliando...")
    rec = client.post("/api/outbox/reconcile", headers=headers).json()
    print(f"    repaired={rec['repaired']}")
    # wait for reconcile to take effect (retry instead of fixed sleep)
    for _ in range(10):
        time.sleep(2)
        diff2 = client.get("/api/outbox/diff", headers=headers).json()
        if diff2.get("ok"):
            break
    print(f"    diff después: missing={len(diff2['missing_in_derived'])} extra={len(diff2['extra_in_derived'])} ok={diff2['ok']}")

    # cleanup project
    client.delete(f"/api/projects/{project_id}", headers=headers)
    client.post("/api/outbox/run", headers=headers)
    client.post("/api/outbox/reconcile", headers=headers)
    # also clean the earlier orphan project from the first failed run
    # (best effort: reconcile already handled all pg/neo4j drift)

    output = ROOT / "docs" / "pruebas" / "evidencias" / "f7_falla_parcial.json"
    output.write_text(
        json.dumps(
            {
                "project_id": project_id,
                "diff_antes": diff1,
                "diff_despues": diff2,
                "repaired": rec["repaired"],
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    print(f"Evidencia: {output}")
    assert diff1["missing_in_derived"], "se esperaba divergencia con Neo4j caído"
    assert diff2["ok"], "el reconcile no dejó el diff limpio"
    print("OK: falla parcial simulada y reparada.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
