# Backend: API наполнения

FastAPI + Peewee + PostgreSQL.

- `GET /api/region` — каналы, категории, сервисы, поддержка, аналитика
- `GET /health` — проверка живости
- Статика мини-приложения раздаётся с того же порта из `public/`

Зависимости ставятся в **корневой** `.venv` проекта.

## Подготовка

```sql
CREATE DATABASE region_services;
```

Из корня репозитория:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
cp .env.example .env   # DB_HOST, DB_NAME, DB_USER, DB_PASSWORD
```

## Запуск

```bash
source .venv/bin/activate
python main.py
```

Откройте http://localhost:8000

| Флаг | Смысл |
|------|--------|
| `--rebuild` | Принудительно `yarn build` |
| `--skip-build` | Не собирать фронт (нужен готовый `public/`) |

## Seed

При **первом** старте, если таблица `categories` пуста, заливается:

1. `static/region.json`, иначе
2. `static/region.example.json`

Повторные запуски seed не делают. Принудительно:

```bash
source .venv/bin/activate
python backend/scripts/seed_from_json.py
# или
python backend/scripts/seed_from_json.py --json static/region.json
```

Скрипты сами добавляют корень проекта и `backend/` в `sys.path` — запускайте из корня репозитория.

## Правка контента

- Веб-админка: http://localhost:8080/ (папка `admin/`, API `/api/admin/*` на порту `ADMIN_PORT`)
- SQL: [README_admin.md](../README_admin.md)
