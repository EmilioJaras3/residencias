#!/usr/bin/env python3
"""Reproducible sequential API timing sample; outputs provenance, not claims."""

from __future__ import annotations

import argparse
import json
import os
import statistics
import time
from datetime import datetime, timezone
from pathlib import Path

import httpx
from dotenv import load_dotenv
if __package__:
    from .run_catalog_api import evidence_provenance
else:
    from run_catalog_api import evidence_provenance

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
BASE = f"http://127.0.0.1:{os.environ.get('API_PORT', '8001')}"


def summarize_samples(samples: list[float], expected_samples: int) -> dict[str, float | int]:
    if len(samples) != expected_samples or expected_samples < 20:
        raise ValueError("sample set must match the requested count and contain at least 20 observations")
    ordered = sorted(samples)
    return {
        "n": len(samples),
        "mean_ms": round(statistics.mean(samples), 2),
        "p50_ms": round(statistics.median(samples), 2),
        "p95_ms": round(ordered[max(0, int(0.95 * len(ordered)) - 1)], 2),
        "min_ms": round(min(samples), 2),
        "max_ms": round(max(samples), 2),
    }


def evidence_output() -> Path:
    """Keep historical measurements intact; write a timestamped new capture."""
    directory = ROOT / "docs" / "pruebas" / "evidencias"
    output = directory / "f7_rendimiento.json"
    if output.exists():
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        output = directory / f"f7_rendimiento_{stamp}.json"
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--requests", type=int, default=100, help="sequential measured requests per endpoint (20-2000)")
    parser.add_argument("--interval-ms", type=int, default=600, help="delay between requests, excluded from latency (default: 600)")
    args = parser.parse_args()
    if not 20 <= args.requests <= 2000:
        parser.error("--requests must be between 20 and 2000")
    if not 0 <= args.interval_ms <= 5000:
        parser.error("--interval-ms must be between 0 and 5000")
    password = os.environ.get("SEED_PASSWORD")
    if not password:
        raise SystemExit("Set SEED_PASSWORD in .env before measuring the API.")

    client = httpx.Client(base_url=BASE, timeout=30)
    login = client.post("/api/auth/login", json={"username": os.environ.get("CATALOG_USERNAME", "coordinacion@redresidencias.upch"), "password": password})
    if login.status_code != 200 or not login.json().get("csrf_token"):
        raise SystemExit(f"Login failed with HTTP {login.status_code}; response body omitted.")
    headers = {"X-CSRF-Token": login.json()["csrf_token"]}
    student_client = httpx.Client(base_url=BASE, timeout=30)
    student_login = student_client.post("/api/auth/login", json={"username": os.environ.get("CATALOG_STUDENT_USERNAME", "mateo@redresidencias.upch"), "password": password})
    if student_login.status_code != 200 or not student_login.json().get("csrf_token"):
        raise SystemExit(f"Student login failed with HTTP {student_login.status_code}; response body omitted.")
    student_headers = {"X-CSRF-Token": student_login.json()["csrf_token"]}
    endpoints = [
        ("GET", "/api/health"),
        ("GET", "/api/students"),
        ("GET", "/api/projects"),
        ("GET", "/api/graph/recommendations/10000000-0000-4000-8000-000000000202"),
        ("GET", "/api/outbox/diff"),
    ]
    results = {}
    for method, path in endpoints:
        samples = []
        for _ in range(args.requests):
            time.sleep(args.interval_ms / 1000)
            start = time.perf_counter()
            actor, actor_headers = (student_client, student_headers) if "/graph/recommendations/" in path else (client, headers)
            response = actor.request(method, path, headers=actor_headers)
            samples.append((time.perf_counter() - start) * 1000)
            if response.status_code != 200:
                raise SystemExit(f"{method} {path} returned HTTP {response.status_code}; no measurements written.")
            payload = response.json()
            if path == "/api/health" and (payload.get("status") != "ok" or not all(payload.get(key) is True for key in ("postgres", "mongo", "neo4j"))):
                raise SystemExit("Health is degraded; no measurements written.")
            if path in {"/api/students", "/api/projects", "/api/graph/recommendations/10000000-0000-4000-8000-000000000202"} and (not isinstance(payload, list) or not payload):
                raise SystemExit(f"{path} returned no representative records; no measurements written.")
            if path == "/api/outbox/diff" and payload.get("ok") is not True:
                raise SystemExit("Outbox diff is inconsistent; no measurements written.")
        results[path] = {
            **summarize_samples(samples, args.requests),
            "interval_ms": args.interval_ms,
            "provenance": evidence_provenance(method="sequential HTTP GET", requests=args.requests, concurrency=1),
        }

    output = evidence_output()
    output.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(results, indent=2, ensure_ascii=False))
    client.close()
    student_client.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
