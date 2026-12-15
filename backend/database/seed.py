"""Seed region config from static/region.json (or region.example.json)."""

from __future__ import annotations

import json
import logging
from pathlib import Path

from config import PROJECT_ROOT
from database.models import (
    Analytics,
    Category,
    Channel,
    ChannelCategory,
    Service,
    ServiceCategory,
    SupportItem,
    db,
)

logger = logging.getLogger(__name__)


def resolve_json_path(explicit: str | Path | None = None) -> Path:
    if explicit:
        path = Path(explicit)
        if not path.is_file():
            raise FileNotFoundError(f"JSON not found: {path}")
        return path

    candidates = [
        PROJECT_ROOT / "static" / "region.json",
        PROJECT_ROOT / "static" / "region.example.json",
    ]
    for path in candidates:
        if path.is_file():
            return path
    raise FileNotFoundError("Neither static/region.json nor static/region.example.json found")


def clear_tables() -> None:
    """Очистка таблиц. Вызывать внутри db.atomic() вместе с вставкой."""
    ServiceCategory.delete().execute()
    ChannelCategory.delete().execute()
    Service.delete().execute()
    Channel.delete().execute()
    Category.delete().execute()
    SupportItem.delete().execute()
    Analytics.delete().execute()


ALLOWED_TYPES = frozenset({"channel", "chatbot", "site", "miniApp", "form"})


def validate_item_type(raw: str | None, *, context: str) -> str:
    value = (raw or "").strip()
    if value not in ALLOWED_TYPES:
        raise ValueError(
            f"{context}: недопустимый type={raw!r}. "
            f"Допустимо: {', '.join(sorted(ALLOWED_TYPES))}"
        )
    return value


def seed_from_data(data: dict) -> None:
    """Вставка данных. Вызывать внутри db.atomic()."""
    for index, item in enumerate(data.get("categories") or []):
        Category.create(
            id=item["id"],
            name=item["name"],
            icon=item.get("icon"),
            show_on_main=bool(item.get("show_on_main", False)),
            sort_order=index,
        )

    for index, item in enumerate(data.get("channels") or []):
        Channel.create(
            id=item["id"],
            name=item["name"],
            description=item["description"],
            icon=item.get("icon"),
            type=validate_item_type(item.get("type"), context=f"channels[{index}] id={item.get('id')}"),
            owner=item["owner"],
            link=item["link"],
            tags_json=json.dumps(item.get("tags") or [], ensure_ascii=False),
            popular=bool(item.get("popular", False)),
            federal=bool(item.get("federal", False)),
            sort_order=index,
        )
        for category_id in item.get("category_ids") or []:
            ChannelCategory.create(channel=item["id"], category=category_id)

    for index, item in enumerate(data.get("services") or []):
        Service.create(
            id=item["id"],
            name=item["name"],
            description=item["description"],
            icon=item.get("icon"),
            type=validate_item_type(item.get("type"), context=f"services[{index}] id={item.get('id')}"),
            owner=item["owner"],
            link=item["link"],
            tags_json=json.dumps(item.get("tags") or [], ensure_ascii=False),
            popular=bool(item.get("popular", False)),
            federal=bool(item.get("federal", False)),
            sort_order=index,
        )
        for category_id in item.get("category_ids") or []:
            ServiceCategory.create(service=item["id"], category=category_id)

    support = data.get("support") or {}
    for kind in ("chatbot", "operator", "techSupport"):
        entry = support.get(kind)
        if entry is None:
            SupportItem.create(kind=kind, name=None, description=None, link=None)
        else:
            SupportItem.create(
                kind=kind,
                name=entry.get("name"),
                description=entry.get("description"),
                link=entry.get("link"),
            )

    analytics = data.get("analytics") or {}
    mytracker = analytics.get("mytracker") or {}
    yandex = analytics.get("yandexMetrika") or {}
    Analytics.create(
        mytracker_enabled=bool(mytracker.get("enabled", False)),
        mytracker_tracker_id=str(mytracker.get("trackerId") or ""),
        yandex_metrika_enabled=bool(yandex.get("enabled", False)),
        yandex_metrika_counter_id=str(yandex.get("counterId") or ""),
    )


def seed_data(*, force: bool = False, json_path: str | Path | None = None) -> None:
    """Заполняет БД из JSON. По умолчанию только если categories пусты."""
    if not force and Category.select().count() > 0:
        logger.info("Seed пропущен: в БД уже есть категории")
        return

    path = resolve_json_path(json_path)
    data = json.loads(path.read_text(encoding="utf-8"))

    with db.atomic():
        if force:
            clear_tables()
        seed_from_data(data)
    logger.info("Seed выполнен из %s", path)


def build_region_config() -> dict:
    channel_cats: dict[str, list[str]] = {}
    for link in ChannelCategory.select():
        channel_cats.setdefault(link.channel_id, []).append(link.category_id)

    service_cats: dict[str, list[str]] = {}
    for link in ServiceCategory.select():
        service_cats.setdefault(link.service_id, []).append(link.category_id)

    categories = []
    for row in Category.select().order_by(Category.sort_order, Category.id):
        item: dict = {
            "id": row.id,
            "name": row.name,
            "sort_order": row.sort_order,
        }
        if row.icon:
            item["icon"] = row.icon
        if row.show_on_main:
            item["show_on_main"] = True
        categories.append(item)

    channels = []
    for row in Channel.select().order_by(Channel.sort_order, Channel.id):
        item = {
            "id": row.id,
            "name": row.name,
            "description": row.description,
            "type": row.type,
            "owner": row.owner,
            "link": row.link,
            "category_ids": channel_cats.get(row.id, []),
            "sort_order": row.sort_order,
        }
        if row.icon:
            item["icon"] = row.icon
        if row.tags:
            item["tags"] = row.tags
        if row.popular:
            item["popular"] = True
        if row.federal:
            item["federal"] = True
        channels.append(item)

    services = []
    for row in Service.select().order_by(Service.sort_order, Service.id):
        item = {
            "id": row.id,
            "name": row.name,
            "description": row.description,
            "type": row.type,
            "owner": row.owner,
            "link": row.link,
            "category_ids": service_cats.get(row.id, []),
            "sort_order": row.sort_order,
        }
        if row.icon:
            item["icon"] = row.icon
        if row.tags:
            item["tags"] = row.tags
        if row.popular:
            item["popular"] = True
        if row.federal:
            item["federal"] = True
        services.append(item)

    support: dict = {}
    for row in SupportItem.select():
        if row.name and row.description and row.link:
            support[row.kind] = {
                "name": row.name,
                "description": row.description,
                "link": row.link,
            }
        else:
            support[row.kind] = None

    analytics_row = Analytics.select().first()
    if analytics_row is None:
        analytics = {
            "mytracker": {"enabled": False, "trackerId": ""},
            "yandexMetrika": {"enabled": False, "counterId": ""},
        }
    else:
        analytics = {
            "mytracker": {
                "enabled": bool(analytics_row.mytracker_enabled),
                "trackerId": analytics_row.mytracker_tracker_id or "",
            },
            "yandexMetrika": {
                "enabled": bool(analytics_row.yandex_metrika_enabled),
                "counterId": analytics_row.yandex_metrika_counter_id or "",
            },
        }

    return {
        "channels": channels,
        "categories": categories,
        "services": services,
        "support": support,
        "analytics": analytics,
    }
