#!/usr/bin/env python3
"""Smoke-тест API и сборки конфига из БД."""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = BACKEND_DIR.parent
sys.path.insert(0, str(ROOT_DIR))
sys.path.insert(0, str(BACKEND_DIR))

from config import settings  # noqa: E402
from database import init_db  # noqa: E402
from database.models import _parse_tags, db  # noqa: E402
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

    # DB build (read-only)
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
        check("channels have category_ids", all("category_ids" in ch for ch in cfg["channels"]))
        check("services have category_ids", all("category_ids" in svc for svc in cfg["services"]))

    # corrupt tags must not crash — без мутации живой БД
    check("corrupt tags_json tolerated", _parse_tags("{not-json") is None)
    check("non-list tags_json tolerated", _parse_tags('{"a":1}') is None)
    check("valid tags_json parsed", _parse_tags('["a","b"]') == ["a", "b"])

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

    # seed JSON не должен отдаваться со статики SPA (html=True может отдать index.html)
    try:
        req = urllib.request.Request(f"{BASE}/region.json", method="GET")
        with urllib.request.urlopen(req, timeout=5) as resp:
            raw = resp.read()
            ctype = (resp.headers.get("content-type") or "").lower()
            if "json" in ctype:
                try:
                    payload = json.loads(raw.decode("utf-8"))
                except json.JSONDecodeError:
                    payload = None
                is_seed = isinstance(payload, dict) and "channels" in payload and "categories" in payload
                check("GET /region.json not seed JSON", not is_seed)
            else:
                check("GET /region.json not seed JSON", True, "spa/html fallback")
    except urllib.error.HTTPError as exc:
        check("GET /region.json not seed JSON", exc.code in (404, 405), f"status={exc.code}")
    except urllib.error.URLError as exc:
        check("GET /region.json not seed JSON", False, str(exc))

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
