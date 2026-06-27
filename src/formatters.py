"""Форматирование карточек рецептов и списков для Telegram."""

from typing import Any

# Лимит подписи к фото в Telegram
CAPTION_MAX = 1024
# Макс. число ингредиентов в карточке
MAX_INGREDIENTS = 12
# Макс. длина инструкции (символы)
INSTRUCTION_MAX = 600


def stars(rating: int | None) -> str:
    """Строка звёзд для рейтинга 1–5 или «без рейтинга»."""
    if rating is None:
        return "☆☆☆☆☆ (без рейтинга)"
    filled = min(max(rating, 1), 5)
    return "⭐" * filled + "☆" * (5 - filled)


def format_ingredients(meal: dict[str, Any], limit: int = MAX_INGREDIENTS) -> str:
    """Список ингредиентов с мерами (не более limit штук)."""
    lines: list[str] = []
    total = 0
    for i in range(1, 21):
        ingredient = (meal.get(f"strIngredient{i}") or "").strip()
        measure = (meal.get(f"strMeasure{i}") or "").strip()
        if ingredient:
            total += 1
            if len(lines) < limit:
                line = f"• {ingredient}"
                if measure:
                    line += f" — {measure}"
                lines.append(line)
    if not lines:
        return "—"
    if total > limit:
        lines.append(f"… и ещё {total - limit}")
    return "\n".join(lines)


def _video_line(meal: dict[str, Any]) -> str:
    """Строка видеорецепта — всегда в конце карточки."""
    youtube = (meal.get("strYoutube") or "").strip()
    if youtube:
        return f"🎬 Видеорецепт: {youtube}"
    return "🎬 Видеорецепт: не найден."


def _truncate_instructions(text: str, max_len: int) -> str:
    """Обрезает инструкцию до max_len символов."""
    text = (text or "").strip()
    if not text:
        return "—"
    if len(text) <= max_len:
        return text
    return (
        text[:max_len].rstrip()
        + "…\n<i>полная инструкция доступна в источнике/API</i>"
    )


def _build_caption(meal: dict[str, Any], instruction_limit: int) -> str:
    """Собирает текст карточки; видеорецепт — последняя строка."""
    title = meal.get("strMeal", "Без названия")
    category = meal.get("strCategory") or "—"
    area = meal.get("strArea") or "—"
    ingredients = format_ingredients(meal)
    instructions = _truncate_instructions(meal.get("strInstructions", ""), instruction_limit)
    video = _video_line(meal)

    return "\n".join(
        [
            f"<b>{title}</b>",
            f"📂 Категория: {category}",
            f"🌍 Кухня: {area}",
            "",
            "<b>Ингредиенты:</b>",
            ingredients,
            "",
            "<b>Инструкция:</b>",
            instructions,
            "",
            video,
        ]
    )


def format_meal_caption(meal: dict[str, Any]) -> str:
    """
    Текст карточки для send_photo / send_message.
    Видеорецепт всегда в конце; при нехватке места укорачивается инструкция.
    """
    # Пробуем уменьшать инструкцию, но не трогаем строку видеорецепта
    for instruction_limit in (INSTRUCTION_MAX, 500, 400, 300, 200, 100, 50):
        text = _build_caption(meal, instruction_limit)
        if len(text) <= CAPTION_MAX:
            return text

    # Крайний случай: минимальная инструкция + видео гарантированно в конце
    video = _video_line(meal)
    title = meal.get("strMeal", "Без названия")
    category = meal.get("strCategory") or "—"
    area = meal.get("strArea") or "—"
    ingredients = format_ingredients(meal, limit=8)
    header = (
        f"<b>{title}</b>\n"
        f"📂 Категория: {category}\n"
        f"🌍 Кухня: {area}\n\n"
        f"<b>Ингредиенты:</b>\n{ingredients}\n\n"
        f"<b>Инструкция:</b>\n…\n\n"
    )
    # Обрезаем заголовок+ингредиенты, но сохраняем video в конце
    room = CAPTION_MAX - len(video) - 1
    if room < len(header):
        header = header[: room - 3] + "…\n\n"
    return header + video


def format_favorites_list(favorites: list[dict[str, Any]]) -> str:
    """Список избранных рецептов пользователя."""
    if not favorites:
        return "У вас пока нет избранных рецептов."

    lines = ["<b>❤️ Мои рецепты</b>\n"]
    for idx, fav in enumerate(favorites, 1):
        rating_str = stars(fav.get("rating"))
        title = fav.get("title", "—")
        category = fav.get("category") or "—"
        area = fav.get("area") or "—"
        has_video = "✅" if fav.get("youtube_url") else "❌"
        lines.append(
            f"{idx}. {rating_str}\n"
            f"   <b>{title}</b>\n"
            f"   📂 {category} | 🌍 {area} | 🎬 {has_video}\n"
        )
    return "\n".join(lines)
