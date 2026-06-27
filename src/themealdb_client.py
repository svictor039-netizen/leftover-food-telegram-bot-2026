"""Клиент TheMealDB API через aiohttp."""

import logging
from typing import Any

import aiohttp

from src.config import THEMEALDB_BASE_URL

logger = logging.getLogger(__name__)


def extract_ingredients(meal: dict[str, Any]) -> list[dict[str, str]]:
    """Собирает ингредиенты и меры из полей strIngredient1..20."""
    ingredients: list[dict[str, str]] = []
    for i in range(1, 21):
        ingredient = (meal.get(f"strIngredient{i}") or "").strip()
        measure = (meal.get(f"strMeasure{i}") or "").strip()
        if ingredient:
            ingredients.append({"ingredient": ingredient, "measure": measure})
    return ingredients


async def _get(session: aiohttp.ClientSession, endpoint: str) -> dict[str, Any] | None:
    """GET-запрос к TheMealDB с логированием."""
    url = f"{THEMEALDB_BASE_URL}{endpoint}"
    try:
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=15)) as resp:
            resp.raise_for_status()
            data = await resp.json()
            logger.info("TheMealDB OK: %s", endpoint)
            return data
    except aiohttp.ClientError as exc:
        logger.error("TheMealDB ошибка API: %s — %s", endpoint, exc)
        return None


async def search_by_name(
    session: aiohttp.ClientSession, query: str
) -> list[dict[str, Any]]:
    """Поиск рецептов по названию."""
    logger.info("Поиск рецепта: query=%r", query)
    data = await _get(session, f"search.php?s={query.strip()}")
    if not data or not data.get("meals"):
        return []
    return data["meals"]


async def lookup_by_id(
    session: aiohttp.ClientSession, meal_id: str
) -> dict[str, Any] | None:
    """Полная карточка рецепта по idMeal."""
    data = await _get(session, f"lookup.php?i={meal_id}")
    if not data or not data.get("meals"):
        return None
    return data["meals"][0]


async def random_meal(session: aiohttp.ClientSession) -> dict[str, Any] | None:
    """Случайный рецепт."""
    logger.info("Запрос случайного рецепта")
    data = await _get(session, "random.php")
    if not data or not data.get("meals"):
        return None
    return data["meals"][0]
