"""Read-only проверка дубликатов в recipes.json проекта Leftover Food."""

import json
import logging
import re
from pathlib import Path
from typing import Any

from src.config import LEFTOVERFOOD_RECIPES_JSON, IMPORT_QUEUE_JSON

logger = logging.getLogger(__name__)


def normalize_title(title: str) -> str:
    """Нормализация названия: lowercase, без лишних пробелов и пунктуации."""
    text = title.lower().strip()
    text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _load_recipes_titles() -> list[str]:
    """Читает titles из recipes.json (только чтение)."""
    path = Path(LEFTOVERFOOD_RECIPES_JSON)
    if not path.exists():
        logger.error("recipes.json не найден: %s", path)
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        recipes = data.get("recipes", [])
        return [r.get("title", "") for r in recipes if r.get("title")]
    except (json.JSONDecodeError, OSError) as exc:
        logger.error("Ошибка чтения recipes.json: %s", exc)
        return []


def find_similar_recipe(title: str) -> str | None:
    """
    Ищет точное или очень похожее название в Leftover Food.
    «Очень похожее» — нормализованное совпадение или вхождение одного в другое.
    """
    normalized = normalize_title(title)
    if not normalized:
        return None

    for existing_title in _load_recipes_titles():
        existing_norm = normalize_title(existing_title)
        if not existing_norm:
            continue
        if normalized == existing_norm:
            return existing_title
        # Похожесть: одно название содержит другое (мин. 4 символа)
        if len(normalized) >= 4 and len(existing_norm) >= 4:
            if normalized in existing_norm or existing_norm in normalized:
                return existing_title
    return None


def _load_queue() -> list[dict[str, Any]]:
    """Загружает очередь предложений из JSON."""
    path = Path(IMPORT_QUEUE_JSON)
    if not path.exists():
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError) as exc:
        logger.error("Ошибка чтения очереди: %s", exc)
        return []


def _save_queue(items: list[dict[str, Any]]) -> None:
    """Сохраняет очередь в JSON (только файл проекта бота)."""
    path = Path(IMPORT_QUEUE_JSON)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)


def is_in_queue(themealdb_id: str) -> bool:
    """Проверяет, есть ли themealdb_id уже в очереди."""
    return any(item.get("themealdb_id") == themealdb_id for item in _load_queue())


def add_to_queue(user_id: int, meal: dict[str, Any], ingredients: list[dict[str, str]]) -> bool:
    """
    Добавляет рецепт в очередь на проверку.
    Возвращает False, если дубликат уже в очереди.
    """
    themealdb_id = str(meal.get("idMeal", ""))
    if is_in_queue(themealdb_id):
        return False

    duplicate_title = find_similar_recipe(meal.get("strMeal", ""))

    from datetime import datetime, timezone

    entry = {
        "queued_at": datetime.now(timezone.utc).isoformat(),
        "user_id": user_id,
        "source": "TheMealDB",
        "themealdb_id": themealdb_id,
        "title": meal.get("strMeal", ""),
        "category": meal.get("strCategory"),
        "area": meal.get("strArea"),
        "image_url": meal.get("strMealThumb"),
        "youtube_url": meal.get("strYoutube") or None,
        "source_url": meal.get("strSource") or None,
        "ingredients": ingredients,
        "instructions": meal.get("strInstructions", ""),
        "status": "queued_for_review",
        "leftoverfood_duplicate_check": {
            "checked": True,
            "possible_duplicate": duplicate_title is not None,
            "matched_title": duplicate_title,
        },
    }

    items = _load_queue()
    items.append(entry)
    _save_queue(items)
    logger.info(
        "Добавлено в import_queue: themealdb_id=%s user_id=%s",
        themealdb_id,
        user_id,
    )
    return True


def get_queue_summary() -> tuple[int, list[str]]:
    """Количество записей и последние 5 названий."""
    items = _load_queue()
    titles = [item.get("title", "—") for item in items[-5:]]
    return len(items), titles
