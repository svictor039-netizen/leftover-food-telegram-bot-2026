"""Загрузка настроек бота из переменных окружения."""

import os
from pathlib import Path

from dotenv import load_dotenv

# Загружаем .env из корня проекта
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
THEMEALDB_API_KEY = os.getenv("THEMEALDB_API_KEY", "1")
LEFTOVERFOOD_RECIPES_JSON = os.getenv(
    "LEFTOVERFOOD_RECIPES_JSON",
    r"C:\OSPanel\home\leftoverfood.local\data\recipes.json",
)
IMPORT_QUEUE_JSON = os.getenv(
    "IMPORT_QUEUE_JSON",
    str(PROJECT_ROOT / "data" / "themealdb_import_queue.json"),
)
DATABASE_PATH = os.getenv(
    "DATABASE_PATH",
    str(PROJECT_ROOT / "data" / "bot.db"),
)
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = PROJECT_ROOT / "logs" / "bot.log"

THEMEALDB_BASE_URL = f"https://www.themealdb.com/api/json/v1/{THEMEALDB_API_KEY}/"
