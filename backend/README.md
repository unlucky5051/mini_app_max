# Backend: API наполнения

FastAPI + Peewee + PostgreSQL.

- `GET /api/region` — каналы, категории, сервисы, поддержка, аналитика
- `GET /health` — проверка живости
- Статика мини-приложения раздаётся с того же порта из `public/`

## Подготовка

```sql
CREATE DATABASE region_services;
```

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # DB_HOST, DB_NAME, DB_USER, DB_PASSWORD
```

## Запуск (из корня репозитория)

```bash
source backend/.venv/bin/activate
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
cd backend
source .venv/bin/activate
python scripts/seed_from_json.py
# или
python scripts/seed_from_json.py --json ../static/region.json
```

## Правка контента

См. [README_admin.md](../README_admin.md) — SQL для добавления / изменения / удаления.
