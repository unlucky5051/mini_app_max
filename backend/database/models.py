import json
import logging

from peewee import (
    AutoField,
    BooleanField,
    CharField,
    ForeignKeyField,
    IntegerField,
    Model,
    PostgresqlDatabase,
    TextField,
)

logger = logging.getLogger(__name__)

db = PostgresqlDatabase(None)
db.autoconnect = False

ALL_TABLES: list = []


class BaseModel(Model):
    class Meta:
        database = db


class Category(BaseModel):
    id = CharField(max_length=128, primary_key=True)
    name = CharField(max_length=255)
    icon = CharField(max_length=512, null=True)
    show_on_main = BooleanField(default=False)
    sort_order = IntegerField(default=0)

    class Meta:
        table_name = "categories"


class Channel(BaseModel):
    id = CharField(max_length=128, primary_key=True)
    name = CharField(max_length=255)
    description = TextField()
    icon = CharField(max_length=512, null=True)
    type = CharField(max_length=32)
    owner = CharField(max_length=255)
    link = CharField(max_length=1024)
    tags_json = TextField(default="[]")
    popular = BooleanField(default=False)
    federal = BooleanField(default=False)
    sort_order = IntegerField(default=0)

    class Meta:
        table_name = "channels"

    @property
    def tags(self) -> list[str] | None:
        return _parse_tags(self.tags_json)


class Service(BaseModel):
    id = CharField(max_length=128, primary_key=True)
    name = CharField(max_length=255)
    description = TextField()
    icon = CharField(max_length=512, null=True)
    type = CharField(max_length=32)
    owner = CharField(max_length=255)
    link = CharField(max_length=1024)
    tags_json = TextField(default="[]")
    popular = BooleanField(default=False)
    federal = BooleanField(default=False)
    sort_order = IntegerField(default=0)

    class Meta:
        table_name = "services"

    @property
    def tags(self) -> list[str] | None:
        return _parse_tags(self.tags_json)


def _parse_tags(raw: str | None) -> list[str] | None:
    try:
        value = json.loads(raw or "[]")
    except (TypeError, json.JSONDecodeError):
        logger.warning("Некорректный tags_json: %r", raw)
        return None
    if not isinstance(value, list):
        return None
    tags = [str(item) for item in value]
    return tags or None


class ChannelCategory(BaseModel):
    id = AutoField()
    channel = ForeignKeyField(Channel, backref="category_links", on_delete="CASCADE", column_name="channel_id")
    category = ForeignKeyField(Category, backref="channel_links", on_delete="CASCADE", column_name="category_id")

    class Meta:
        table_name = "channel_categories"
        indexes = ((("channel", "category"), True),)


class ServiceCategory(BaseModel):
    id = AutoField()
    service = ForeignKeyField(Service, backref="category_links", on_delete="CASCADE", column_name="service_id")
    category = ForeignKeyField(Category, backref="service_links", on_delete="CASCADE", column_name="category_id")

    class Meta:
        table_name = "service_categories"
        indexes = ((("service", "category"), True),)


class SupportItem(BaseModel):
    kind = CharField(max_length=32, primary_key=True)
    name = CharField(max_length=255, null=True)
    description = TextField(null=True)
    link = CharField(max_length=1024, null=True)

    class Meta:
        table_name = "support_items"


class Analytics(BaseModel):
    id = AutoField()
    mytracker_enabled = BooleanField(default=False)
    mytracker_tracker_id = CharField(max_length=128, default="")
    yandex_metrika_enabled = BooleanField(default=False)
    yandex_metrika_counter_id = CharField(max_length=128, default="")

    class Meta:
        table_name = "analytics"


def init_db(host: str, port: int, name: str, user: str, password: str) -> None:
    db.init(name, host=host, port=port, user=user, password=password)
    with db.connection_context():
        db.create_tables(ALL_TABLES, safe=True)
    logger.info("База данных инициализирована.")


ALL_TABLES.extend(
    [
        Category,
        Channel,
        Service,
        ChannelCategory,
        ServiceCategory,
        SupportItem,
        Analytics,
    ]
)
