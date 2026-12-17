from __future__ import annotations

import logging
import os
import subprocess
import sys
import threading
from pathlib import Path

import uvicorn

from config import PROJECT_NAME, settings

ROOT = Path(__file__).resolve().parent
BACKEND_DIR = ROOT / "backend"

logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL, logging.INFO),
    format="%(asctime)s  %(levelname)-8s  %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


def _yarn() -> str:
    return "yarn.cmd" if sys.platform == "win32" else "yarn"


def _ensure_frontend_build() -> None:
    index = ROOT / "public" / "index.html"
    if index.is_file() and "--skip-build" in sys.argv:
        logger.info("Frontend: %s (--skip-build)", index.parent)
        return

    if index.is_file() and "--rebuild" not in sys.argv:
        logger.info("Frontend: %s", index.parent)
        return

    logger.info("Собираем frontend (yarn build)...")
    subprocess.run([_yarn(), "build"], cwd=str(ROOT), check=True)


def _run_admin() -> None:
    config = uvicorn.Config(
        "api.admin_app:app",
        host=settings.ADMIN_HOST,
        port=settings.ADMIN_PORT,
        log_level=settings.LOG_LEVEL.lower(),
        lifespan="on",
    )
    uvicorn.Server(config).run()


def main() -> None:
    if not (ROOT / "package.json").is_file():
        raise FileNotFoundError(f"package.json не найден в {ROOT}")
    if not (BACKEND_DIR / "api" / "app.py").is_file():
        raise FileNotFoundError(f"backend не найден в {BACKEND_DIR}")

    _ensure_frontend_build()

    # ROOT — config.py; BACKEND_DIR — пакеты api.* / database.*
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(BACKEND_DIR))
    os.chdir(ROOT)

    skip_admin = "--no-admin" in sys.argv
    if not skip_admin:
        thread = threading.Thread(target=_run_admin, name="admin-uvicorn", daemon=True)
        thread.start()
        logger.info("Админка: %s", settings.admin_public_url)

    logger.info("%s: %s", PROJECT_NAME, settings.miniapp_public_url)
    uvicorn.run(
        "api.app:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        log_level=settings.LOG_LEVEL.lower(),
        lifespan="on",
    )


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("Остановка")
