#!/usr/bin/env python3
"""Smoke-тест API и сборки конфига из БД."""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from config import settings  # noqa: E402
from database import init_db  # noqa: E402
from database.models import Channel, db  # noqa: E402
from database.seed import build_region_config  # noqa: E402

BASE = f"http://127.0.0.1:{settings.API_PORT}"
REQUIRED_ROOT = ("channels", "categories", "services", "support", "analytics")


def http_json(path: str) -> tuple[int, dict | list]:
    req = urllib.request.Request(f"{BASE}{path}", headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def main() -> int:
    failed = 0

    def check(name: str, ok: bool, detail: str = "") -> None:
        nonlocal failed
        mark = "OK" if ok else "FAIL"
        print(f"[{mark}] {name}" + (f" — {detail}" if detail else ""))
        if not ok:
            failed += 1

    # DB build
    init_db(
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        name=settings.DB_NAME,
        user=settings.DB_USER,
        password=settings.DB_PASSWORD,
    )
    with db.connection_context():
        cfg = build_region_config()
        check("build_region_config keys", all(k in cfg for k in REQUIRED_ROOT))
        check("channels not empty", len(cfg["channels"]) > 0, str(len(cfg["channels"])))
        check("categories not empty", len(cfg["categories"]) > 0, str(len(cfg["categories"])))
        check("services not empty", len(cfg["services"]) > 0, str(len(cfg["services"])))
        check("analytics.mytracker present", "mytracker" in cfg["analytics"])
        # corrupt tags must not crash
        channel = Channel.select().first()
        original = channel.tags_json
        channel.tags_json = "{not-json"
        channel.save()
        try:
            build_region_config()
            check("corrupt tags_json tolerated", True)
        except Exception as exc:  # noqa: BLE001
            check("corrupt tags_json tolerated", False, str(exc))
        finally:
            channel.tags_json = original
            channel.save()

    # HTTP
    try:
        status, health = http_json("/health")
        check("GET /health", status == 200 and health.get("status") == "ok")
    except urllib.error.URLError as exc:
        check("GET /health", False, f"API недоступен: {exc}")
        return 1

    status, region = http_json("/api/region")
    check("GET /api/region status", status == 200)
    check("GET /api/region shape", isinstance(region, dict) and all(k in region for k in REQUIRED_ROOT))
    if isinstance(region, dict):
        check(
            "API counts match DB build",
            len(region["channels"]) == len(cfg["channels"])
            and len(region["services"]) == len(cfg["services"]),
        )

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
