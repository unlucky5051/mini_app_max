#!/usr/bin/env python3
"""Принудительный seed из JSON (перезаписывает таблицы)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = BACKEND_DIR.parent
sys.path.insert(0, str(ROOT_DIR))
sys.path.insert(0, str(BACKEND_DIR))

from config import settings  # noqa: E402
from database import init_db, seed_data  # noqa: E402
from database.models import db  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed region config into PostgreSQL")
    parser.add_argument("--json", help="Path to region JSON file")
    args = parser.parse_args()

    init_db(
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        name=settings.DB_NAME,
        user=settings.DB_USER,
        password=settings.DB_PASSWORD,
    )
    with db.connection_context():
        seed_data(force=True, json_path=args.json)
    print("OK")


if __name__ == "__main__":
    main()
