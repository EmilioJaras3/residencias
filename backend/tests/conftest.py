from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("PYTHONUTF8", "1")

import pytest
from fastapi.testclient import TestClient

from backend.app.main import app

PASSWORD = "RedResidencias2026!"


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture
def coord_client(client):
    r = client.post("/api/auth/login", json={"username": "coordinacion@redresidencias.upch", "password": PASSWORD})
    assert r.status_code == 200
    csrf = r.json()["csrf_token"]
    client.headers.update({"X-CSRF-Token": csrf})
    return client


@pytest.fixture
def student_client():
    with TestClient(app) as c:
        r = c.post("/api/auth/login", json={"username": "mateo@redresidencias.upch", "password": PASSWORD})
        assert r.status_code == 200
        c.headers.update({"X-CSRF-Token": r.json()["csrf_token"]})
        yield c
