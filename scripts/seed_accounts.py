#!/usr/bin/env python3
"""Aprovisiona cuentas de demostración (F6).

Crea una cuenta por cada estudiante y asesor sembrados, más una cuenta de
coordinación. Las contraseñas usan SEED_PASSWORD (default: RedResidencias2026!).
Idempotente por identificador_login.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv

load_dotenv(ROOT / ".env")

from backend.app.config import SEED_PASSWORD
from backend.app.db import pg_conn
from backend.app.repos.relational import get_cuenta_by_login, create_cuenta
from backend.app.security import hash_password

ACCOUNTS = [
    ("lucia@redresidencias.upch", "ESTUDIANTE", "10000000-0000-4000-8000-000000000201", None),
    ("mateo@redresidencias.upch", "ESTUDIANTE", "10000000-0000-4000-8000-000000000202", None),
    ("ana@redresidencias.upch", "ESTUDIANTE", "10000000-0000-4000-8000-000000000203", None),
    ("asesora@redresidencias.upch", "ASESOR", None, "10000000-0000-4000-8000-000000000301"),
    ("asesor.horizonte@redresidencias.upch", "ASESOR", None, "10000000-0000-4000-8000-000000000302"),
    ("asesora.andina@redresidencias.upch", "ASESOR", None, "10000000-0000-4000-8000-000000000303"),
    ("coordinacion@redresidencias.upch", "COORDINACION", None, None),
]


def main() -> int:
    password_hash = hash_password(SEED_PASSWORD)
    created = 0
    for username, rol, estudiante_id, asesor_id in ACCOUNTS:
        if get_cuenta_by_login(username):
            print(f"  ya existe: {username}")
            continue
        create_cuenta(username, password_hash, rol, estudiante_id, asesor_id)
        created += 1
        print(f"  creada: {username} ({rol})")
    print(f"Cuentas creadas en esta ejecución: {created}")
    print(f"Contraseña de demostración: {SEED_PASSWORD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
