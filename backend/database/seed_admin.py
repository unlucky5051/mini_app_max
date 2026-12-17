"""Первичный админ из ADMIN_LOGIN / ADMIN_PASSWORD."""

from __future__ import annotations

import logging

import bcrypt

from config import settings
from database.models import AdminUser

logger = logging.getLogger(__name__)


def _hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def seed_admin() -> None:
    login = (settings.ADMIN_LOGIN or "").strip()
    password = settings.ADMIN_PASSWORD or ""
    if not login or not password:
        logger.warning("Seed админа пропущен: задайте ADMIN_LOGIN и ADMIN_PASSWORD в .env")
        return

    row = AdminUser.get_or_none(AdminUser.login == login)
    if row is not None:
        return

    AdminUser.create(login=login, password_hash=_hash_password(password))
    logger.info("Создан админ: %s", login)
