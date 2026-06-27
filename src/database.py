"""Работа с SQLite: избранное и рейтинги пользователей."""

import logging
from datetime import datetime, timezone
from typing import Any

import aiosqlite

from src.config import DATABASE_PATH

logger = logging.getLogger(__name__)


def _now_iso() -> str:
    """Текущее время в ISO-формате UTC."""
    return datetime.now(timezone.utc).isoformat()


async def init_db() -> None:
    """Создаёт таблицу favorites, если её ещё нет."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS favorites (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                meal_id TEXT NOT NULL,
                title TEXT NOT NULL,
                category TEXT,
                area TEXT,
                image_url TEXT,
                youtube_url TEXT,
                source_url TEXT,
                rating INTEGER DEFAULT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                UNIQUE(user_id, meal_id)
            )
            """
        )
        await db.commit()
    logger.info("База данных инициализирована: %s", DATABASE_PATH)


async def add_favorite(user_id: int, meal: dict[str, Any]) -> bool:
    """
    Добавляет рецепт в избранное.
    Возвращает True при успехе, False если рецепт уже есть.
    """
    now = _now_iso()
    async with aiosqlite.connect(DATABASE_PATH) as db:
        try:
            await db.execute(
                """
                INSERT INTO favorites (
                    user_id, meal_id, title, category, area,
                    image_url, youtube_url, source_url,
                    created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    user_id,
                    str(meal.get("idMeal", "")),
                    meal.get("strMeal", ""),
                    meal.get("strCategory"),
                    meal.get("strArea"),
                    meal.get("strMealThumb"),
                    meal.get("strYoutube") or None,
                    meal.get("strSource") or None,
                    now,
                    now,
                ),
            )
            await db.commit()
            logger.info(
                "Добавлено в избранное: user_id=%s meal_id=%s",
                user_id,
                meal.get("idMeal"),
            )
            return True
        except aiosqlite.IntegrityError:
            logger.info(
                "Рецепт уже в избранном: user_id=%s meal_id=%s",
                user_id,
                meal.get("idMeal"),
            )
            return False


async def set_rating(user_id: int, meal_id: str, rating: int) -> bool:
    """
    Сохраняет рейтинг для рецепта в избранном.
    Если рецепта нет — сначала добавляет его без полных данных API.
    """
    now = _now_iso()
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT id FROM favorites WHERE user_id = ? AND meal_id = ?",
            (user_id, meal_id),
        )
        row = await cursor.fetchone()
        if row:
            await db.execute(
                """
                UPDATE favorites SET rating = ?, updated_at = ?
                WHERE user_id = ? AND meal_id = ?
                """,
                (rating, now, user_id, meal_id),
            )
        else:
            # Рейтинг без избранного — создаём минимальную запись
            await db.execute(
                """
                INSERT INTO favorites (
                    user_id, meal_id, title, rating, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (user_id, meal_id, f"Meal #{meal_id}", rating, now, now),
            )
        await db.commit()
    logger.info(
        "Рейтинг сохранён: user_id=%s meal_id=%s rating=%s",
        user_id,
        meal_id,
        rating,
    )
    return True


async def get_favorites(user_id: int) -> list[dict[str, Any]]:
    """Избранное пользователя: сначала 5★, потом 4…1, без рейтинга в конце."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            """
            SELECT * FROM favorites
            WHERE user_id = ?
            ORDER BY rating DESC NULLS LAST, updated_at DESC
            """,
            (user_id,),
        )
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]


async def get_favorite(user_id: int, meal_id: str) -> dict[str, Any] | None:
    """Одна запись избранного по meal_id."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM favorites WHERE user_id = ? AND meal_id = ?",
            (user_id, meal_id),
        )
        row = await cursor.fetchone()
        return dict(row) if row else None
