# Отчёт по домашнему заданию

## Тема

Telegram-бот для поиска рецептов через API.

**Название проекта:** Leftover Food Recipe Bot 2026  
**Путь:** `D:\AI Agents\Leftover Food Telegram Bot 2026`

---

## Что реализовано

| Функция | Статус |
|---------|--------|
| Поиск рецептов через TheMealDB API (`search.php`, `lookup.php`, `random.php`) | ✅ |
| Карточка рецепта с изображением (`send_photo`) | ✅ |
| Ингредиенты, категория, кухня, инструкция | ✅ |
| Ссылка на видеорецепт YouTube (если есть) | ✅ |
| Избранное в SQLite (`favorites`) | ✅ |
| Рейтинг 1–5 звёзд (отдельно для каждого пользователя) | ✅ |
| «Мои рецепты» с сортировкой: `rating DESC NULLS LAST, updated_at DESC` | ✅ |
| Безопасная очередь предложений для Leftover Food | ✅ |
| Read-only проверка дубликатов в `recipes.json` | ✅ |
| Логирование в `logs/bot.log` | ✅ |

---

## Стек технологий

- Python 3.11+
- aiogram 3.x
- aiohttp
- python-dotenv
- aiosqlite (SQLite)
- logging

---

## Почему это полезно

Бот может стать **Telegram-витриной** проекта Leftover Food:

- пользователи быстро находят рецепты через TheMealDB;
- лучшие рецепты сохраняются в избранное с рейтингом;
- интересные блюда попадают в **очередь на модерацию**, а не напрямую на сайт;
- администратор может просмотреть `themealdb_import_queue.json` и решить, добавлять ли рецепт вручную.

---

## Безопасность

1. **Сайт не изменяется автоматически** — нет записи в production, Supabase, Android.
2. **recipes.json используется только для чтения** — проверка похожих названий.
3. **Новые предложения** попадают только в `data/themealdb_import_queue.json` со статусом `queued_for_review`.
4. **Токен бота** хранится в `.env`, не в коде.
5. **`.env` и `bot.db`** добавлены в `.gitignore`.

---

## Как проверить (пошагово)

1. Запустить бота: `python bot.py`
2. В Telegram: `/start`
3. **🔍 Найти рецепт** → ввести `chicken`
4. Выбрать рецепт из списка → открыть карточку с фото
5. Нажать **❤️ В избранное**
6. Нажать **⭐ Оценить** → выбрать **⭐5**
7. Открыть **❤️ Мои рецепты** — рецепт с 5 звёздами сверху
8. Нажать **➕ Предложить добавить на Leftover Food**
9. Открыть **📥 Очередь предложений** — счётчик и названия
10. Убедиться, что `C:\OSPanel\home\leftoverfood.local\data\recipes.json` **не изменился**

---

## Файлы для сдачи ДЗ

- `README.md` — инструкция по запуску
- `HOMEWORK_REPORT.md` — этот отчёт
- `bot.py` + папка `src/` — исходный код
- `requirements.txt`, `.env.example`
- `data/themealdb_import_queue.json` — пример очереди (после теста)

---

## API TheMealDB

Базовый URL: `https://www.themealdb.com/api/json/v1/{KEY}/`

Использованные методы:

- `search.php?s=<query>` — поиск по названию
- `lookup.php?i=<meal_id>` — полная карточка
- `random.php` — случайный рецепт

---

**Статус проекта:** `leftover_food_recipe_bot_homework_project_created`
