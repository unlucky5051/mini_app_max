from __future__ import annotations

import logging
import os
import subprocess
import sys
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

    host_label = "localhost" if settings.API_HOST == "0.0.0.0" else settings.API_HOST
    logger.info("%s: http://%s:%s", PROJECT_NAME, host_label, settings.API_PORT)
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
