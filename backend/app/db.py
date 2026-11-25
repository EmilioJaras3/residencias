from __future__ import annotations

import threading

import psycopg
from neo4j import GraphDatabase
from pymongo import MongoClient

from backend.app.config import (
    MONGO_DB,
    MONGO_HOST,
    MONGO_PASSWORD,
    MONGO_PORT,
    MONGO_USER,
    NEO4J_PASSWORD,
    NEO4J_URI,
    NEO4J_USER,
    POSTGRES_DB,
    POSTGRES_HOST,
    POSTGRES_PASSWORD,
    POSTGRES_PORT,
    POSTGRES_USER,
)

_local = threading.local()
_mongo_client: MongoClient | None = None
_neo4j_driver = None


def _new_pg_conn() -> psycopg.Connection:
    return psycopg.connect(
        host=POSTGRES_HOST,
        port=POSTGRES_PORT,
        dbname=POSTGRES_DB,
        user=POSTGRES_USER,
        password=POSTGRES_PASSWORD,
        autocommit=False,
    )


def pg_conn() -> psycopg.Connection:
    conn = getattr(_local, "conn", None)
    if conn is None or conn.closed:
        conn = _new_pg_conn()
        _local.conn = conn
    else:
        try:
            ts = conn.info.transaction_status
            if ts in (3, 4):  # INERROR, UNKNOWN
                conn.rollback()
        except Exception:  # noqa: BLE001
            try:
                conn.close()
            except Exception:  # noqa: BLE001
                pass
            conn = _new_pg_conn()
            _local.conn = conn
    return conn


def mongo_db():
    global _mongo_client
    if _mongo_client is None:
        _mongo_client = MongoClient(
            host=MONGO_HOST,
            port=MONGO_PORT,
            username=MONGO_USER,
            password=MONGO_PASSWORD,
            authSource="admin",
        )
    return _mongo_client[MONGO_DB]


def neo4j_driver():
    global _neo4j_driver
    if _neo4j_driver is not None:
        try:
            _neo4j_driver.verify_connectivity()
        except Exception:  # noqa: BLE001
            try:
                _neo4j_driver.close()
            except Exception:  # noqa: BLE001
                pass
            _neo4j_driver = None
    if _neo4j_driver is None:
        _neo4j_driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    return _neo4j_driver


def close_all() -> None:
    global _mongo_client, _neo4j_driver
    conn = getattr(_local, "conn", None)
    if conn is not None and not conn.closed:
        conn.close()
    _local.conn = None
    if _mongo_client is not None:
        _mongo_client.close()
    _mongo_client = None
    if _neo4j_driver is not None:
        _neo4j_driver.close()
    _neo4j_driver = None
