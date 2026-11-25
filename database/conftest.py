from __future__ import annotations

import psycopg
import pytest
from neo4j import GraphDatabase
from pymongo import MongoClient

from database.helpers import mongo_kwargs, neo4j_auth, neo4j_uri, pg_kwargs


@pytest.fixture
def pg():
    conn = psycopg.connect(**pg_kwargs())
    try:
        yield conn
    finally:
        conn.rollback()
        conn.close()


@pytest.fixture
def pg_auto():
    conn = psycopg.connect(**pg_kwargs(), autocommit=True)
    try:
        yield conn
    finally:
        conn.close()


@pytest.fixture(scope="session")
def mongo_db():
    client = MongoClient(**mongo_kwargs())
    try:
        yield client["redresidencias"]
    finally:
        client.close()


@pytest.fixture(scope="session")
def neo4j_driver():
    driver = GraphDatabase.driver(neo4j_uri(), auth=neo4j_auth())
    try:
        yield driver
    finally:
        driver.close()
