from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")


def pg_kwargs() -> dict:
    return {
        "host": "127.0.0.1",
        "port": int(os.environ.get("POSTGRES_PORT", "55433")),
        "dbname": os.environ.get("POSTGRES_DB", "redresidencias"),
        "user": os.environ.get("POSTGRES_USER", "redresidencias"),
        "password": os.environ["POSTGRES_PASSWORD"],
    }


def mongo_kwargs() -> dict:
    return {
        "host": "127.0.0.1",
        "port": int(os.environ.get("MONGO_PORT", "57018")),
        "username": os.environ.get("MONGO_INITDB_ROOT_USERNAME", "redresidencias_admin"),
        "password": os.environ["MONGO_PASSWORD"],
        "authSource": "admin",
    }


def neo4j_uri() -> str:
    return f"bolt://127.0.0.1:{os.environ.get('NEO4J_PORT', '57688')}"


def neo4j_auth() -> tuple[str, str]:
    return ("neo4j", os.environ["NEO4J_PASSWORD"])
