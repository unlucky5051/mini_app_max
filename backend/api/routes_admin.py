"""JSON API админки: auth + CRUD наполнения + upload иконок."""

from __future__ import annotations

import json
import logging
import re
from typing import Any

import bcrypt
from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile
from pydantic import BaseModel, Field

from api.deps import require_admin
from api.media_utils import ICON_FOLDERS, save_icon_upload
from config import settings
from database.models import (
    AdminUser,
    Analytics,
    Category,
    Channel,
    ChannelCategory,
    Service,
    ServiceCategory,
    SupportItem,
    db,
)
from database.seed import ALLOWED_TYPES, build_region_config

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/admin", tags=["admin"])

_ID_RE = re.compile(r"^[a-zA-Z0-9_-]{1,128}$")
_SUPPORT_KINDS = ("chatbot", "operator", "techSupport")


class LoginBody(BaseModel):
    login: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=256)


class CategoryBody(BaseModel):
    id: str = Field(min_length=1, max_length=128)
    name: str = Field(min_length=1, max_length=255)
    icon: str | None = Field(default=None, max_length=512)
    show_on_main: bool = False
    sort_order: int = 0


class CategoryUpdateBody(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    icon: str | None = Field(default=None, max_length=512)
    show_on_main: bool = False
    sort_order: int = 0


class ItemBody(BaseModel):
    id: str = Field(min_length=1, max_length=128)
    name: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1, max_length=8000)
    icon: str | None = Field(default=None, max_length=512)
    type: str = Field(min_length=1, max_length=32)
    owner: str = Field(min_length=1, max_length=255)
    link: str = Field(min_length=1, max_length=1024)
    tags: list[str] = Field(default_factory=list)
    popular: bool = False
    federal: bool = False
    sort_order: int = 0
    category_ids: list[str] = Field(default_factory=list)


class ItemUpdateBody(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1, max_length=8000)
    icon: str | None = Field(default=None, max_length=512)
    type: str = Field(min_length=1, max_length=32)
    owner: str = Field(min_length=1, max_length=255)
    link: str = Field(min_length=1, max_length=1024)
    tags: list[str] = Field(default_factory=list)
    popular: bool = False
    federal: bool = False
    sort_order: int = 0
    category_ids: list[str] = Field(default_factory=list)


class SupportEntryBody(BaseModel):
    name: str | None = Field(default=None, max_length=255)
    description: str | None = Field(default=None, max_length=8000)
    link: str | None = Field(default=None, max_length=1024)


class SupportBody(BaseModel):
    chatbot: SupportEntryBody | None = None
    operator: SupportEntryBody | None = None
    techSupport: SupportEntryBody | None = None


class AnalyticsBody(BaseModel):
    mytracker_enabled: bool = False
    mytracker_tracker_id: str = Field(default="", max_length=128)
    yandex_metrika_enabled: bool = False
    yandex_metrika_counter_id: str = Field(default="", max_length=128)


def _validate_id(value: str) -> str:
    value = value.strip()
    if not _ID_RE.match(value):
        raise HTTPException(status_code=400, detail="Некорректный id")
    return value


def _validate_type(value: str) -> str:
    value = value.strip()
    if value not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail="Некорректный type")
    return value


def _normalize_tags(tags: list[str]) -> list[str]:
    result: list[str] = []
    for tag in tags:
        text = str(tag).strip()
        if text and text not in result:
            result.append(text[:64])
    return result[:30]


def _validate_category_ids(category_ids: list[str]) -> list[str]:
    cleaned = [_validate_id(cid) for cid in category_ids]
    if not cleaned:
        return []
    existing = {row.id for row in Category.select().where(Category.id.in_(cleaned))}
    missing = [cid for cid in cleaned if cid not in existing]
    if missing:
        raise HTTPException(status_code=400, detail="Неизвестные категории")
    return cleaned


def _empty_to_none(value: str | None) -> str | None:
    if value is None:
        return None
    text = value.strip()
    return text or None


# --- auth ---


@router.post("/login")
def login(request: Request, body: LoginBody) -> dict[str, Any]:
    login_value = body.login.strip()
    with db.connection_context():
        admin = AdminUser.get_or_none(AdminUser.login == login_value)
        if admin is None or not bcrypt.checkpw(
            body.password.encode("utf-8"),
            admin.password_hash.encode("utf-8"),
        ):
            raise HTTPException(status_code=401, detail="Неверный логин или пароль")
        request.session["admin_id"] = admin.id
        return {
            "ok": True,
            "login": admin.login,
            "miniapp_url": settings.miniapp_public_url,
        }


@router.post("/logout")
def logout(request: Request) -> dict[str, bool]:
    request.session.clear()
    return {"ok": True}


@router.get("/me")
def me(admin: AdminUser = Depends(require_admin)) -> dict[str, Any]:
    return {
        "ok": True,
        "login": admin.login,
        "miniapp_url": settings.miniapp_public_url,
    }


@router.get("/region")
def admin_region(_admin: AdminUser = Depends(require_admin)) -> dict:
    with db.connection_context():
        return build_region_config()


# --- categories ---


@router.post("/categories")
def create_category(
    body: CategoryBody,
    _admin: AdminUser = Depends(require_admin),
) -> dict[str, Any]:
    item_id = _validate_id(body.id)
    with db.connection_context():
        if Category.get_or_none(Category.id == item_id):
            raise HTTPException(status_code=409, detail="Категория уже существует")
        Category.create(
            id=item_id,
            name=body.name.strip(),
            icon=_empty_to_none(body.icon),
            show_on_main=body.show_on_main,
            sort_order=body.sort_order,
        )
    return {"ok": True, "id": item_id}


@router.put("/categories/{item_id}")
def update_category(
    item_id: str,
    body: CategoryUpdateBody,
    _admin: AdminUser = Depends(require_admin),
) -> dict[str, Any]:
    item_id = _validate_id(item_id)
    with db.connection_context():
        row = Category.get_or_none(Category.id == item_id)
        if row is None:
            raise HTTPException(status_code=404, detail="Не найдено")
        row.name = body.name.strip()
        row.icon = _empty_to_none(body.icon)
        row.show_on_main = body.show_on_main
        row.sort_order = body.sort_order
        row.save()
    return {"ok": True, "id": item_id}


@router.delete("/categories/{item_id}")
def delete_category(
    item_id: str,
    _admin: AdminUser = Depends(require_admin),
) -> dict[str, bool]:
    item_id = _validate_id(item_id)
    with db.connection_context():
        row = Category.get_or_none(Category.id == item_id)
        if row is None:
            raise HTTPException(status_code=404, detail="Не найдено")
        ChannelCategory.delete().where(ChannelCategory.category == item_id).execute()
        ServiceCategory.delete().where(ServiceCategory.category == item_id).execute()
        row.delete_instance()
    return {"ok": True}


# --- channels / services ---


def _create_item(*, kind: str, body: ItemBody) -> dict[str, Any]:
    item_id = _validate_id(body.id)
    item_type = _validate_type(body.type)
    tags = _normalize_tags(body.tags)
    model = Channel if kind == "channels" else Service
    link_model = ChannelCategory if kind == "channels" else ServiceCategory
    fk_field = "channel" if kind == "channels" else "service"

    with db.connection_context():
        if model.get_or_none(model.id == item_id):
            raise HTTPException(status_code=409, detail="Уже существует")
        category_ids = _validate_category_ids(body.category_ids)
        model.create(
            id=item_id,
            name=body.name.strip(),
            description=body.description.strip(),
            icon=_empty_to_none(body.icon),
            type=item_type,
            owner=body.owner.strip(),
            link=body.link.strip(),
            tags_json=json.dumps(tags, ensure_ascii=False),
            popular=body.popular,
            federal=body.federal,
            sort_order=body.sort_order,
        )
        for category_id in category_ids:
            link_model.create(**{fk_field: item_id, "category": category_id})
    return {"ok": True, "id": item_id}


def _update_item(*, kind: str, item_id: str, body: ItemUpdateBody) -> dict[str, Any]:
    item_id = _validate_id(item_id)
    item_type = _validate_type(body.type)
    tags = _normalize_tags(body.tags)
    model = Channel if kind == "channels" else Service
    link_model = ChannelCategory if kind == "channels" else ServiceCategory
    fk_field = "channel" if kind == "channels" else "service"

    with db.connection_context():
        row = model.get_or_none(model.id == item_id)
        if row is None:
            raise HTTPException(status_code=404, detail="Не найдено")
        category_ids = _validate_category_ids(body.category_ids)
        row.name = body.name.strip()
        row.description = body.description.strip()
        row.icon = _empty_to_none(body.icon)
        row.type = item_type
        row.owner = body.owner.strip()
        row.link = body.link.strip()
        row.tags_json = json.dumps(tags, ensure_ascii=False)
        row.popular = body.popular
        row.federal = body.federal
        row.sort_order = body.sort_order
        row.save()

        link_model.delete().where(getattr(link_model, fk_field) == item_id).execute()
        for category_id in category_ids:
            link_model.create(**{fk_field: item_id, "category": category_id})
    return {"ok": True, "id": item_id}


def _delete_item(*, kind: str, item_id: str) -> dict[str, bool]:
    item_id = _validate_id(item_id)
    model = Channel if kind == "channels" else Service
    link_model = ChannelCategory if kind == "channels" else ServiceCategory
    fk_field = "channel" if kind == "channels" else "service"

    with db.connection_context():
        row = model.get_or_none(model.id == item_id)
        if row is None:
            raise HTTPException(status_code=404, detail="Не найдено")
        link_model.delete().where(getattr(link_model, fk_field) == item_id).execute()
        row.delete_instance()
    return {"ok": True}


@router.post("/channels")
def create_channel(body: ItemBody, _admin: AdminUser = Depends(require_admin)) -> dict:
    return _create_item(kind="channels", body=body)


@router.put("/channels/{item_id}")
def update_channel(
    item_id: str,
    body: ItemUpdateBody,
    _admin: AdminUser = Depends(require_admin),
) -> dict:
    return _update_item(kind="channels", item_id=item_id, body=body)


@router.delete("/channels/{item_id}")
def delete_channel(item_id: str, _admin: AdminUser = Depends(require_admin)) -> dict:
    return _delete_item(kind="channels", item_id=item_id)


@router.post("/services")
def create_service(body: ItemBody, _admin: AdminUser = Depends(require_admin)) -> dict:
    return _create_item(kind="services", body=body)


@router.put("/services/{item_id}")
def update_service(
    item_id: str,
    body: ItemUpdateBody,
    _admin: AdminUser = Depends(require_admin),
) -> dict:
    return _update_item(kind="services", item_id=item_id, body=body)


@router.delete("/services/{item_id}")
def delete_service(item_id: str, _admin: AdminUser = Depends(require_admin)) -> dict:
    return _delete_item(kind="services", item_id=item_id)


# --- support / analytics ---


@router.put("/support")
def update_support(
    body: SupportBody,
    _admin: AdminUser = Depends(require_admin),
) -> dict[str, bool]:
    payload = {
        "chatbot": body.chatbot,
        "operator": body.operator,
        "techSupport": body.techSupport,
    }
    with db.connection_context():
        for kind in _SUPPORT_KINDS:
            entry = payload.get(kind)
            name = description = link = None
            if entry is not None:
                name = _empty_to_none(entry.name)
                description = _empty_to_none(entry.description)
                link = _empty_to_none(entry.link)
                # Все три поля нужны, чтобы пункт показывался в мини-приложении
                if not (name and description and link):
                    name = description = link = None

            row = SupportItem.get_or_none(SupportItem.kind == kind)
            if row is None:
                SupportItem.create(kind=kind, name=name, description=description, link=link)
            else:
                row.name = name
                row.description = description
                row.link = link
                row.save()
    return {"ok": True}


@router.put("/analytics")
def update_analytics(
    body: AnalyticsBody,
    _admin: AdminUser = Depends(require_admin),
) -> dict[str, bool]:
    with db.connection_context():
        row = Analytics.select().first()
        if row is None:
            Analytics.create(
                mytracker_enabled=body.mytracker_enabled,
                mytracker_tracker_id=body.mytracker_tracker_id.strip(),
                yandex_metrika_enabled=body.yandex_metrika_enabled,
                yandex_metrika_counter_id=body.yandex_metrika_counter_id.strip(),
            )
        else:
            row.mytracker_enabled = body.mytracker_enabled
            row.mytracker_tracker_id = body.mytracker_tracker_id.strip()
            row.yandex_metrika_enabled = body.yandex_metrika_enabled
            row.yandex_metrika_counter_id = body.yandex_metrika_counter_id.strip()
            row.save()
    return {"ok": True}


# --- upload ---


@router.post("/upload/{folder}")
async def upload_icon(
    folder: str,
    file: UploadFile = File(...),
    _admin: AdminUser = Depends(require_admin),
) -> dict[str, Any]:
    if folder not in ICON_FOLDERS:
        raise HTTPException(status_code=400, detail="Недопустимая папка")
    filename = await save_icon_upload(folder, file)
    return {"ok": True, "filename": filename, "url": f"/static/{folder}/{filename}"}
