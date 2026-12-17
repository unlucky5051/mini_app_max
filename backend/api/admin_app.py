"""Отдельное приложение админки (порт ADMIN_PORT)."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from api.routes_admin import router as admin_router
from config import PROJECT_ROOT, settings
from database import init_db, seed_admin, seed_data
from database.models import db

logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL, logging.INFO),
    format="%(asctime)s  %(levelname)-8s  %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

ADMIN_DIR = PROJECT_ROOT / "admin"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db(
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        name=settings.DB_NAME,
        user=settings.DB_USER,
        password=settings.DB_PASSWORD,
    )
    with db.connection_context():
        seed_data()
        seed_admin()
    host_label = "localhost" if settings.ADMIN_HOST == "0.0.0.0" else settings.ADMIN_HOST
    logger.info("Админка: http://%s:%s", host_label, settings.ADMIN_PORT)
    yield


app = FastAPI(title="Админка наполнения", lifespan=lifespan)
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SESSION_SECRET,
    same_site="lax",
    https_only=False,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(admin_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


if ADMIN_DIR.is_dir() and (ADMIN_DIR / "index.html").is_file():
    app.mount("/", StaticFiles(directory=str(ADMIN_DIR), html=True), name="admin")
else:
    logger.warning("Админка не найдена (%s)", ADMIN_DIR)
