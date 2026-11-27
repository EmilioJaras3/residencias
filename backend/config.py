from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

DATABASE_URL_PG = None  # built from env


def env(name: str, default: str | None = None) -> str:
    value = os.environ.get(name, default)
    if value is None:
        raise RuntimeError(f"Falta variable de entorno {name}")
    return value


POSTGRES_HOST = os.environ.get("POSTGRES_HOST", "127.0.0.1")
POSTGRES_PORT = int(os.environ.get("POSTGRES_PORT", "55433"))
POSTGRES_DB = os.environ.get("POSTGRES_DB", "redresidencias")
POSTGRES_USER = os.environ.get("POSTGRES_USER", "redresidencias")
POSTGRES_PASSWORD = env("POSTGRES_PASSWORD")

MONGO_HOST = os.environ.get("MONGO_HOST", "127.0.0.1")
MONGO_PORT = int(os.environ.get("MONGO_PORT", "57018"))
MONGO_DB = os.environ.get("MONGO_DB", "redresidencias")
MONGO_USER = os.environ.get("MONGO_INITDB_ROOT_USERNAME", "redresidencias_admin")
MONGO_PASSWORD = env("MONGO_PASSWORD")

NEO4J_URI = os.environ.get("NEO4J_URI", f"bolt://127.0.0.1:{os.environ.get('NEO4J_PORT', '57688')}")
NEO4J_USER = os.environ.get("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = env("NEO4J_PASSWORD")

API_HOST = os.environ.get("API_HOST", "0.0.0.0")
API_PORT = int(os.environ.get("API_PORT", "8001"))
SESSION_TTL_HOURS = int(os.environ.get("SESSION_TTL_HOURS", "8"))
CSRF_COOKIE = "rr_csrf"
SESSION_COOKIE = "rr_session"
CORS_ORIGINS = [o.strip() for o in os.environ.get("CORS_ORIGINS", "http://127.0.0.1:5173,http://localhost:5173").split(",") if o.strip()]
SERVICE_API_KEY = os.environ.get("SERVICE_API_KEY", "dev-service-key-change-me")
COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "false").lower() in ("1", "true", "yes")

