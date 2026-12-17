"""Сохранение иконок в static/static и зеркало в public/static."""

from __future__ import annotations

import logging
import re
import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile

from config import PROJECT_ROOT

logger = logging.getLogger(__name__)

ICON_FOLDERS = frozenset({"categories", "channels", "services"})
ALLOWED_EXTENSIONS = frozenset({".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"})
MAX_UPLOAD_BYTES = 2 * 1024 * 1024

_SAFE_NAME = re.compile(r"[^a-zA-Z0-9._-]+")


def _source_dir(folder: str) -> Path:
    return PROJECT_ROOT / "static" / "static" / folder


def _public_dir(folder: str) -> Path:
    return PROJECT_ROOT / "public" / "static" / folder


def sanitize_filename(name: str) -> str:
    base = Path(name).name
    stem = _SAFE_NAME.sub("_", Path(base).stem).strip("._") or "icon"
    suffix = Path(base).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Недопустимый тип файла")
    return f"{stem[:80]}{suffix}"


def unique_filename(folder: str, filename: str) -> str:
    target = _source_dir(folder) / filename
    if not target.exists():
        return filename
    stem = Path(filename).stem
    suffix = Path(filename).suffix
    return f"{stem}_{uuid.uuid4().hex[:8]}{suffix}"


async def save_icon_upload(folder: str, upload: UploadFile) -> str:
    if folder not in ICON_FOLDERS:
        raise HTTPException(status_code=400, detail="Недопустимая папка")

    original = upload.filename or "icon.png"
    filename = unique_filename(folder, sanitize_filename(original))

    data = await upload.read()
    if not data:
        raise HTTPException(status_code=400, detail="Пустой файл")
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=400, detail="Файл слишком большой")

    source = _source_dir(folder)
    source.mkdir(parents=True, exist_ok=True)
    path = source / filename
    path.write_bytes(data)

    public = _public_dir(folder)
    if public.parent.is_dir():
        public.mkdir(parents=True, exist_ok=True)
        (public / filename).write_bytes(data)

    logger.info("Загружена иконка %s/%s (%s байт)", folder, filename, len(data))
    return filename
