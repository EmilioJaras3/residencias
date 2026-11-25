#!/usr/bin/env python3
"""Medición básica de rendimiento (F7)."""

from __future__ import annotations

import json
import statistics
import time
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

    endpoints = [
        ("GET", "/api/health", None),
        ("GET", "/api/students", None),
        ("GET", "/api/projects", None),
        ("GET", "/api/graph/recommendations/10000000-0000-4000-8000-000000000202", None),
        ("GET", "/api/outbox/diff", None),
    ]

    results = {}
    for method, path, body in endpoints:
        times = []
        for _ in range(20):
            start = time.perf_counter()
            resp = client.request(method, path, headers=headers, json=body)
            elapsed = (time.perf_counter() - start) * 1000
            times.append(elapsed)
            assert resp.status_code == 200, (path, resp.status_code, resp.text)
        results[path] = {
            "n": len(times),
            "mean_ms": round(statistics.mean(times), 2),
            "p50_ms": round(statistics.median(times), 2),
            "p95_ms": round(sorted(times)[int(0.95 * len(times)) - 1], 2),
            "min_ms": round(min(times), 2),
            "max_ms": round(max(times), 2),
        }

    output = ROOT / "docs" / "pruebas" / "evidencias" / "f7_rendimiento.json"
    output.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(results, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
