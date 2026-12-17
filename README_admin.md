# Администрирование наполнения

Контент мини-приложения хранится в **PostgreSQL**. Правки подхватываются без пересборки фронта — достаточно обновить страницу приложения.

## Веб-админка (рекомендуется)

После `python main.py` откройте **http://localhost:8080/** (отдельный порт `ADMIN_PORT`, мини-приложение остаётся на `8000`).

Логин/пароль из корневого `.env`: `ADMIN_LOGIN` / `ADMIN_PASSWORD` (по умолчанию `admin` / `admin`). Смените их и `SESSION_SECRET` перед продом.

Только мини-приложение без админки: `python main.py --no-admin`.

В админке можно:

- добавлять / править / удалять категории, каналы, сервисы
- загружать картинки (пишутся в `static/static/{categories|channels|services}/` и сразу зеркалятся в `public/static/…`, если сборка уже есть)

Поддержка и аналитика по-прежнему правятся SQL / seed — см. разделы ниже.

Исходники UI: папка `admin/`. API: `/api/admin/*` (сессионная cookie).

---

## SQL / psql (альтернатива)

**Первичный seed:** положите `static/region.json` и один раз запустите `python main.py` на пустой БД — таблицы создадутся и заполнятся. Повторные запуски seed не перезаписывают данные.

Подключение (значения из корневого `.env`):

```bash
psql -h localhost -U postgres -d region_services
```

Или любой клиент: DBeaver, pgAdmin, DataGrip.

Проверка ответа API после правок:

```bash
curl http://localhost:8000/api/region
```

Картинки также можно класть вручную в `static/static/categories/`, `static/static/channels/`, `static/static/services/`. В поле `icon` — **имя файла** (`governor.png`) или полный URL (`https://...`). После ручного добавления файлов нужен `yarn build` / `python main.py --rebuild`, если картинок ещё нет в `public/`.

---

## Таблицы

| Таблица | Назначение |
|--------|------------|
| `categories` | Категории на главной и в списках |
| `channels` | Официальные каналы (карусель на главной) |
| `services` | Сервисы |
| `channel_categories` | Связь канал ↔ категории |
| `service_categories` | Связь сервис ↔ категории |
| `support_items` | Блок поддержки (`chatbot` / `operator` / `techSupport`) |
| `analytics` | Счётчики MyTracker и Яндекс.Метрики |

Допустимые значения `type` у каналов и сервисов: `channel`, `chatbot`, `site`, `miniApp`, `form`.

Теги хранятся в `tags_json` как JSON-массив строк, например: `["жкх","вода"]`.

`sort_order` — порядок вывода (меньше = выше).

---

## Категории

### Добавить

```sql
INSERT INTO categories (id, name, icon, show_on_main, sort_order)
VALUES ('housing', 'Дом и ЖКХ', 'housing.png', true, 10);
```

### Изменить

```sql
UPDATE categories
SET name = 'Жильё и ЖКХ',
    show_on_main = true,
    sort_order = 5
WHERE id = 'housing';
```

### Удалить

Сначала уберите связи, затем категорию:

```sql
DELETE FROM service_categories WHERE category_id = 'housing';
DELETE FROM channel_categories WHERE category_id = 'housing';
DELETE FROM categories WHERE id = 'housing';
```

---

## Каналы

### Добавить

```sql
INSERT INTO channels (
  id, name, description, icon, type, owner, link,
  tags_json, popular, federal, sort_order
) VALUES (
  'gubernator_yanao',
  'Артюхов Дмитрий Андреевич',
  'Официальный канал губернатора.',
  'artyuhov.png',
  'chatbot',
  'Власть',
  'https://max.ru/example',
  '["губернатор","власть"]',
  false,
  false,
  0
);

-- привязка к категориям (по желанию)
INSERT INTO channel_categories (channel_id, category_id)
VALUES ('gubernator_yanao', 'housing');
```

### Изменить

```sql
UPDATE channels
SET name = 'Новое название',
    link = 'https://max.ru/new_link',
    tags_json = '["тег1","тег2"]'
WHERE id = 'gubernator_yanao';
```

Сменить категории канала:

```sql
DELETE FROM channel_categories WHERE channel_id = 'gubernator_yanao';
INSERT INTO channel_categories (channel_id, category_id)
VALUES
  ('gubernator_yanao', 'housing'),
  ('gubernator_yanao', 'social');
```

### Удалить

```sql
DELETE FROM channel_categories WHERE channel_id = 'gubernator_yanao';
DELETE FROM channels WHERE id = 'gubernator_yanao';
```

(`channel_categories` также удалятся каскадом при `DELETE FROM channels`, но явная очистка безопаснее.)

---

## Сервисы

### Добавить

```sql
INSERT INTO services (
  id, name, description, icon, type, owner, link,
  tags_json, popular, federal, sort_order
) VALUES (
  'gosuslugi',
  'Госуслуги',
  'Портал государственных услуг.',
  'gosuslugi.png',
  'site',
  'Минцифры России',
  'https://www.gosuslugi.ru',
  '["госуслуги","документы"]',
  true,
  true,
  0
);

INSERT INTO service_categories (service_id, category_id)
VALUES ('gosuslugi', 'housing');
```

У сервиса хотя бы одна категория желательна — иначе он может не попасть в разделы каталога.

### Изменить

```sql
UPDATE services
SET description = 'Обновлённое описание',
    popular = true
WHERE id = 'gosuslugi';
```

### Удалить

```sql
DELETE FROM service_categories WHERE service_id = 'gosuslugi';
DELETE FROM services WHERE id = 'gosuslugi';
```

---

## Поддержка

В таблице ровно три ключа `kind`: `chatbot`, `operator`, `techSupport`.

Чтобы **показать** пункт:

```sql
UPDATE support_items
SET name = 'Чат-бот поддержки',
    description = 'Ответы круглосуточно',
    link = 'https://max.ru/bot/support'
WHERE kind = 'chatbot';
```

Чтобы **скрыть** пункт (все три поля в NULL):

```sql
UPDATE support_items
SET name = NULL, description = NULL, link = NULL
WHERE kind = 'operator';
```

Если строки нет — создайте:

```sql
INSERT INTO support_items (kind, name, description, link)
VALUES ('techSupport', 'Форма обращения', 'Напишите в поддержку', 'https://max.ru/chat/tech')
ON CONFLICT (kind) DO UPDATE
SET name = EXCLUDED.name,
    description = EXCLUDED.description,
    link = EXCLUDED.link;
```

---

## Аналитика

Обычно одна строка в `analytics`:

```sql
UPDATE analytics
SET mytracker_enabled = true,
    mytracker_tracker_id = '3755075',
    yandex_metrika_enabled = true,
    yandex_metrika_counter_id = '85500886'
WHERE id = 1;
```

Если таблицы пусты:

```sql
INSERT INTO analytics (
  mytracker_enabled, mytracker_tracker_id,
  yandex_metrika_enabled, yandex_metrika_counter_id
) VALUES (false, '', false, '');
```

---

## Массовая перезагрузка из JSON

Файл `static/region.json` можно залить целиком (старые данные будут удалены):

```bash
source .venv/bin/activate
python backend/scripts/seed_from_json.py --json static/region.json
```

JSON должен быть валидным: двойные кавычки, без «висячих» запятых, внутри строк кавычки экранировать (`\"`).

---

## Полезные запросы

Список сервисов без категорий:

```sql
SELECT s.id, s.name
FROM services s
LEFT JOIN service_categories sc ON sc.service_id = s.id
WHERE sc.id IS NULL;
```

Сервисы категории:

```sql
SELECT s.id, s.name
FROM services s
JOIN service_categories sc ON sc.service_id = s.id
WHERE sc.category_id = 'housing'
ORDER BY s.sort_order, s.id;
```

Найти по тексту:

```sql
SELECT id, name FROM services
WHERE name ILIKE '%транспорт%' OR description ILIKE '%транспорт%';
```
