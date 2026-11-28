#!/usr/bin/env python3
"""Bootstrap idempotente de las tres bases de RedResidencias UPCH.

Uso:
    python scripts/bootstrap.py            # crea/actualiza sin borrar datos
    python scripts/bootstrap.py --reset    # elimina y recrea (solo local)
    python scripts/bootstrap.py --check    # además ejecuta check_consistency.py

Requiere Docker Compose con los tres servicios levantados y saludables.
COMPOSE_PROJECT_NAME permite usar otra instancia con volúmenes y puertos propios.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]


def run(args: list[str], *, stdin: str | None = None, capture: bool = True) -> str:
    result = subprocess.run(
        args,
        cwd=ROOT,
        input=stdin,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=capture,
    )
    if result.returncode != 0:
        detail = (result.stderr or result.stdout or "").strip()
        for key in ("POSTGRES_PASSWORD", "MONGO_PASSWORD", "NEO4J_PASSWORD"):
            if secret := os.environ.get(key):
                detail = detail.replace(secret, "[redactado]")
        raise RuntimeError(f"Falló {Path(args[0]).name} (código {result.returncode}):\n{detail}")
    return result.stdout


def compose(*args: str, stdin: str | None = None) -> str:
    project = os.environ.get("COMPOSE_PROJECT_NAME") or "redresidencias-upch"
    return run(
        [
            "docker", "compose", "--project-name", project,
            "--file", "docker-compose.yml", "--env-file", ".env", *args,
        ],
        stdin=stdin,
    )


def compose_cp(source: Path, service: str, destination: str) -> None:
    try:
        source_arg = str(source.relative_to(ROOT))
    except ValueError:
        source_arg = str(source)
    compose("cp", source_arg, f"{service}:{destination}")


def _pg_env() -> tuple[str, str, str]:
    return (
        os.environ.get("POSTGRES_USER", "redresidencias"),
        os.environ.get("POSTGRES_DB", "redresidencias"),
        os.environ["POSTGRES_PASSWORD"],
    )


def _mongo_args() -> list[str]:
    return [
        "--host",
        "127.0.0.1",
        "--username",
        os.environ.get("MONGO_INITDB_ROOT_USERNAME", "redresidencias_admin"),
        "--password",
        os.environ["MONGO_PASSWORD"],
        "--authenticationDatabase",
        "admin",
    ]


def _neo4j_args() -> list[str]:
    return [
        "-a",
        "bolt://127.0.0.1:7687",
        "-u",
        "neo4j",
        "-p",
        os.environ["NEO4J_PASSWORD"],
        "--non-interactive",
        "--format",
        "plain",
    ]


def psql_file(path: Path) -> None:
    user, db, password = _pg_env()
    sql = path.read_text(encoding="utf-8")
    compose(
        "exec",
        "-T",
        "-e",
        f"PGPASSWORD={password}",
        "postgres",
        "psql",
        "-h",
        "127.0.0.1",
        "-X",
        "-v",
        "ON_ERROR_STOP=1",
        "-U",
        user,
        "-d",
        db,
        "-f",
        "-",
        stdin=sql,
    )


def psql_command(sql: str) -> str:
    user, db, password = _pg_env()
    return compose(
        "exec",
        "-T",
        "-e",
        f"PGPASSWORD={password}",
        "postgres",
        "psql",
        "-h",
        "127.0.0.1",
        "-XAt",
        "-v",
        "ON_ERROR_STOP=1",
        "-U",
        user,
        "-d",
        db,
        "-c",
        sql,
    )


def mongosh_file(path: Path) -> None:
    remote = f"/tmp/{path.name}"
    compose_cp(path, "mongodb", remote)
    compose(
        "exec",
        "-T",
        "mongodb",
        "mongosh",
        "--quiet",
        *_mongo_args(),
        "--file",
        remote,
    )


def mongosh_eval(script: str) -> str:
    return compose(
        "exec",
        "-T",
        "mongodb",
        "mongosh",
        "--quiet",
        *_mongo_args(),
        "--eval",
        script,
    )


def cypher_file(path: Path) -> None:
    remote = f"/tmp/{path.name}"
    compose_cp(path, "neo4j", remote)
    compose(
        "exec",
        "-T",
        "neo4j",
        "cypher-shell",
        *_neo4j_args(),
        "-f",
        remote,
    )


def cypher_command(query: str) -> str:
    return compose(
        "exec",
        "-T",
        "neo4j",
        "cypher-shell",
        *_neo4j_args(),
        query,
    )


def last_value(output: str) -> str:
    lines = [line.strip() for line in output.splitlines() if line.strip()]
    return lines[-1] if lines else ""


def require_docker() -> None:
    if shutil.which("docker") is None:
        raise RuntimeError("No se encontró el ejecutable docker en PATH.")
    if not (ROOT / ".env").exists():
        raise RuntimeError("Falta .env. Copiá .env.example y configurá las contraseñas.")


def health_check() -> None:
    print("[1/6] Verificando salud de los tres motores...")
    psql_command("SELECT 1;")
    mongosh_eval("db.adminCommand({ ping: 1 }).ok")
    cypher_command("RETURN 1 AS ok;")
    print("      PostgreSQL, MongoDB y Neo4j responden.")


def reset_all() -> None:
    print("[2/6] Reset solicitado: eliminando estructuras locales...")
    psql_command(
        "DROP SCHEMA IF EXISTS public CASCADE; "
        "CREATE SCHEMA public; "
        "GRANT ALL ON SCHEMA public TO CURRENT_USER; "
        "GRANT ALL ON SCHEMA public TO public;"
    )
    mongosh_eval("db.getSiblingDB('redresidencias').dropDatabase();")
    cypher_command("MATCH (n) DETACH DELETE n;")
    print("      PostgreSQL, MongoDB y Neo4j reiniciados.")


def apply_relational() -> None:
    print("[3/6] Aplicando esquema, índices, función y semilla relacional...")
    for name in ("001_schema.sql", "002_indexes.sql", "003_functions.sql"):
        psql_file(ROOT / "database" / "relational" / "schema" / name)
    psql_file(ROOT / "database" / "relational" / "data" / "seed.sql")
    print("      Relacional listo.")


def apply_document() -> None:
    print("[4/6] Aplicando validadores, índices y semilla documental...")
    for name in ("expediente.js", "catalogo_rubricas.js"):
        mongosh_file(ROOT / "database" / "document" / "validators" / name)
    mongosh_file(ROOT / "database" / "document" / "data" / "seed.js")
    print("      Documental listo.")


def apply_graph() -> None:
    print("[5/6] Aplicando restricciones y semilla de grafo...")
    cypher_file(ROOT / "database" / "graph" / "schema" / "constraints.cypher")
    cypher_file(ROOT / "database" / "graph" / "data" / "seed.cypher")
    print("      Grafo listo.")


def summary() -> None:
    print("[6/6] Conteos de control...")
    print("      PostgreSQL identidad:", psql_command("SELECT count(*) FROM identidad;").strip())
    print("      PostgreSQL asignacion:", psql_command("SELECT count(*) FROM asignacion;").strip())
    print("      MongoDB expediente:", mongosh_eval(
        "db.getSiblingDB('redresidencias').expediente.countDocuments({})"
    ).strip())
    print("      MongoDB catalogo_rubricas:", mongosh_eval(
        "db.getSiblingDB('redresidencias').catalogo_rubricas.countDocuments({})"
    ).strip())
    print("      Neo4j nodos:", last_value(cypher_command("MATCH (n) RETURN count(n) AS total;")))
    print("      Neo4j relaciones:", last_value(cypher_command("MATCH ()-[r]->() RETURN count(r) AS total;")))


def main() -> int:
    parser = argparse.ArgumentParser(description="Bootstrap de las tres bases")
    parser.add_argument("--reset", action="store_true", help="elimina y recrea las bases")
    parser.add_argument("--check", action="store_true", help="ejecuta check_consistency.py al final")
    args = parser.parse_args()

    load_dotenv(ROOT / ".env")
    require_docker()
    health_check()
    if args.reset:
        reset_all()
    else:
        print("[2/6] Sin reset: se conservan datos existentes.")
    apply_relational()
    apply_document()
    apply_graph()
    summary()

    if args.check:
        print("[extra] Ejecutando verificación cruzada...")
        run([sys.executable, str(ROOT / "scripts" / "check_consistency.py")])

    print("Bootstrap completado.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
