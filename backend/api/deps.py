"""Зависимости FastAPI: сессия админа."""

from __future__ import annotations

from fastapi import HTTPException, Request

from database.models import AdminUser, db


def get_admin_id(request: Request) -> int | None:
    value = request.session.get("admin_id")
    if value is None:
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def require_admin(request: Request) -> AdminUser:
    admin_id = get_admin_id(request)
    if admin_id is None:
        raise HTTPException(status_code=401, detail="Требуется вход")

    with db.connection_context():
        admin = AdminUser.get_or_none(AdminUser.id == admin_id)

    if admin is None:
        request.session.clear()
        raise HTTPException(status_code=401, detail="Требуется вход")
    return admin
