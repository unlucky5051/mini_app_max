# Сборка и проверка мини-приложения «Сервисы региона»

Кратко: что установить и какие команды выполнить в папке с проектом.

---

## Требования

- **Node.js** — актуальная LTS-версия (минимальная версия 20.x)
- **Yarn** версии 1.x
- **Python** 3.11+
- **PostgreSQL** 14+

Проверка:

```bash
node -v
yarn -v
python3 --version
```

---

## Установка зависимостей

Фронт (корень репозитория):

```bash
yarn install
```

Python (корневой `.venv`):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
cp .env.example .env   # укажите DB_*
```

Создайте БД:

```sql
CREATE DATABASE region_services;
```

---

## Пример работы приложения

1. **Подготовьте картинки** — разархивируйте `static/channels-and-services.zip`, положите `channels/` и `services/` в `static/static/`.
2. **Seed (опционально)** — положите `static/region.json` (или используйте `region.example.json`) и при первом старте API данные попадут в PostgreSQL.
3. **Запустите всё на одном порту** (из корня репозитория):
   ```bash
   source .venv/bin/activate
   python main.py
   ```

Приложение и API: `http://localhost:8000` (фронт из `public/`, данные — `GET /api/region`).  
Пересборка фронта: `python main.py --rebuild`.

Дальше контент правится **прямо в PostgreSQL** — без пересборки фронта.

---

## Где лежат настройки и картинки

| Назначение            | Где                                      |
| --------------------- | ---------------------------------------- |
| Наполнение (рантайм)  | PostgreSQL (`categories`, `channels`, …) |
| Seed JSON (опционально) | `static/region.json`                   |
| Иконки категорий      | `static/static/categories/`              |
| Аватары каналов       | `static/static/channels/`                |
| Иконки сервисов       | `static/static/services/`                |

Подробности API и seed: `backend/README.md`. Структура полей: `docs/region-instruction.md`.

В полях `icon` указывайте **имя файла** (например `housing.png`) или полный URL (`https://…`).

---

## Проверка seed-JSON

```bash
yarn validate
```

Проверяет `static/region.json`, если файл есть (удобно перед `python backend/scripts/seed_from_json.py`).  
Если файла нет — только предупреждение: данные живут в БД.  
Файл seed в сборку SPA не копируется (остаётся только в `static/` для заливки в PostgreSQL).

---

## Сборка фронта

```bash
yarn build
```

Результат — папка `public/`. При `python main.py` фронт и API доступны на одном порту `:8000`, данные — из `GET /api/region`.

---

## См. также

- Быстрый старт и админка наполнения: [README_admin.md](../README_admin.md)
- Наполнение и поля: `docs/region-instruction.md`
- Backend: `backend/README.md`
- Аналитика: `docs/analytics-events.md`
