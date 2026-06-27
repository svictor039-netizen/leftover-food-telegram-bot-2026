# Leftover Food Recipe Bot 2026

Telegram-бот для учебного проекта (ДЗ): поиск рецептов через **TheMealDB API**, избранное, рейтинг и безопасная очередь предложений для проекта **Leftover Food**.

## Что делает бот

- Ищет рецепты по названию (TheMealDB)
- Показывает карточку с фото, ингредиентами и инструкцией
- Показывает ссылку на YouTube-видеорецепт, если есть
- Сохраняет рецепты в избранное (SQLite)
- Позволяет ставить рейтинг 1–5 звёзд
- Показывает «Мои рецепты» с сортировкой: 5★ → 4★ → … → без рейтинга
- Предлагает добавить рецепт на Leftover Food через очередь проверки (без изменения сайта)

## Связь с ДЗ

Проект демонстрирует работу с:

- **Telegram Bot API** (aiogram 3.x)
- **Внешним REST API** (TheMealDB)
- **Локальной БД** (SQLite)
- **JSON-файлами** (очередь предложений, read-only проверка дубликатов)

## Связь с Leftover Food

Бот **не изменяет** production, сайт leftoverfood.ru, Supabase и Android-приложение.

- `C:\OSPanel\home\leftoverfood.local\data\recipes.json` — только **read-only** для проверки похожих названий
- Новые предложения пишутся в `data/themealdb_import_queue.json` со статусом `queued_for_review`

## Как получить Telegram token

1. Откройте [@BotFather](https://t.me/BotFather) в Telegram
2. Отправьте `/newbot`
3. Укажите имя и username бота
4. Скопируйте выданный token в `.env`

## Установка и запуск

```powershell
cd "D:\AI Agents\Leftover Food Telegram Bot 2026"
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Откройте `.env` и задайте:

```
TELEGRAM_BOT_TOKEN=ваш_токен_от_BotFather
```

Остальные переменные можно оставить по умолчанию из `.env.example`.

Запуск:

```powershell
python bot.py
```

Остановка: `Ctrl+C` в терминале.

## Как проверить функции

1. `/start` — приветствие и кнопки меню
2. **🔍 Найти рецепт** → введите `chicken`
3. Откройте рецепт из списка — должно прийти фото и карточка
4. **❤️ В избранное** — сохранение в SQLite
5. **⭐ Оценить** → выберите 5 звёзд
6. **❤️ Мои рецепты** — рецепт с 5★ сверху
7. **➕ Предложить добавить на Leftover Food** — запись в очередь
8. **📥 Очередь предложений** — счётчик и последние названия

## Smoke test checklist

- [ ] Бот запускается без ошибок
- [ ] `/start` показывает меню
- [ ] Поиск `chicken` возвращает результаты
- [ ] Фото рецепта отправляется
- [ ] Ссылка на видео показывается (если есть в API)
- [ ] Избранное сохраняется
- [ ] Рейтинг сохраняется и отображается звёздами
- [ ] Избранное сортируется по рейтингу
- [ ] Очередь предложений создаётся в `data/themealdb_import_queue.json`
- [ ] `recipes.json` сайта **не изменялся**

## Структура проекта

```
├── bot.py                          # Точка входа
├── requirements.txt
├── .env.example
├── README.md
├── HOMEWORK_REPORT.md              # Отчёт для сдачи ДЗ
├── data/
│   ├── bot.db                      # SQLite (создаётся при запуске)
│   └── themealdb_import_queue.json
├── src/
│   ├── config.py
│   ├── database.py
│   ├── themealdb_client.py
│   ├── leftoverfood_checker.py
│   ├── formatters.py
│   ├── keyboards.py
│   └── handlers.py
└── logs/
    └── bot.log
```

## Логи

Логи пишутся в `logs/bot.log`: старт бота, поиск, ответы API, избранное, рейтинг, очередь, ошибки.

## Безопасность

- Не коммитьте `.env` с реальным токеном
- Бот не пишет в `recipes.json` и не деплоит на сайт
- Все данные бота хранятся локально в папке проекта
