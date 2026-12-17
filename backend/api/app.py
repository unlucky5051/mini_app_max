from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from api.routes_region import router as region_router
from config import PROJECT_NAME, PROJECT_ROOT, settings
from database import init_db, seed_admin, seed_data
from database.models import db

logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL, logging.INFO),
    format="%(asctime)s  %(levelname)-8s  %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

FRONTEND_DIST = PROJECT_ROOT / "public"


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
    logger.info("API готов на %s:%s", settings.API_HOST, settings.API_PORT)
    yield


app = FastAPI(title=PROJECT_NAME, lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(region_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


if FRONTEND_DIST.is_dir() and (FRONTEND_DIST / "index.html").is_file():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIST), html=True), name="frontend")
else:
    logger.warning(
        "Сборка фронта не найдена (%s). Запустите yarn build или python main.py",
        FRONTEND_DIST,
    )
