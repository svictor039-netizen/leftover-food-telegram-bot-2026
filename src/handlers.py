"""Обработчики команд и callback-кнопок бота."""

import logging
from typing import Any

import aiohttp
from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from src import database as db
from src.formatters import format_favorites_list, format_meal_caption, stars
from src.keyboards import (
    favorites_keyboard,
    main_menu_keyboard,
    meal_card_keyboard,
    rating_keyboard,
    search_results_keyboard,
)
from src.leftoverfood_checker import (
    add_to_queue,
    find_similar_recipe,
    get_queue_summary,
    is_in_queue,
)
from src.themealdb_client import extract_ingredients, lookup_by_id, random_meal, search_by_name

logger = logging.getLogger(__name__)
router = Router()

WELCOME_TEXT = (
    "Привет! Я Leftover Food Recipe Bot. "
    "Я помогу найти рецепт, сохранить его в избранное, поставить рейтинг "
    "и, если рецепт интересный, предложить добавить его на Leftover Food."
)

HELP_TEXT = (
    "<b>ℹ️ Помощь</b>\n\n"
    "🔍 <b>Найти рецепт</b> — поиск по названию через TheMealDB\n"
    "🎲 <b>Случайный рецепт</b> — случайное блюдо\n"
    "❤️ <b>Мои рецепты</b> — избранное с рейтингом (5★ сверху)\n"
    "📥 <b>Очередь предложений</b> — рецепты на проверку для Leftover Food\n\n"
    "Под карточкой: избранное, оценка, предложение на сайт.\n"
    "Команда /start — главное меню."
)

NOT_FOUND_TEXT = (
    "Рецепт не найден. Попробуйте название на английском, "
    "например: chicken, pasta, soup."
)


class SearchStates(StatesGroup):
    """Состояние ожидания поискового запроса."""

    waiting_query = State()


async def send_meal_card(message: Message, meal: dict[str, Any]) -> None:
    """Отправляет карточку рецепта с фото или текстом."""
    caption = format_meal_caption(meal)
    meal_id = str(meal.get("idMeal", ""))
    keyboard = meal_card_keyboard(meal_id)
    thumb = (meal.get("strMealThumb") or "").strip()

    if thumb:
        await message.answer_photo(
            photo=thumb,
            caption=caption,
            reply_markup=keyboard,
            parse_mode="HTML",
        )
    else:
        await message.answer(
            caption,
            reply_markup=keyboard,
            parse_mode="HTML",
        )


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    """Команда /start — приветствие и главное меню."""
    await state.clear()
    logger.info("Пользователь /start: user_id=%s", message.from_user.id)
    await message.answer(WELCOME_TEXT, reply_markup=main_menu_keyboard())


@router.message(F.text == "ℹ️ Помощь")
@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    """Справка по функциям бота."""
    await message.answer(HELP_TEXT, parse_mode="HTML", reply_markup=main_menu_keyboard())


@router.message(F.text == "🔍 Найти рецепт")
async def btn_search(message: Message, state: FSMContext) -> None:
    """Запрос названия блюда для поиска."""
    await state.set_state(SearchStates.waiting_query)
    await message.answer(
        "Введите название блюда на английском или русском:",
        reply_markup=main_menu_keyboard(),
    )


@router.message(SearchStates.waiting_query)
async def process_search_query(
    message: Message,
    state: FSMContext,
    http_session: aiohttp.ClientSession,
) -> None:
    """Обработка поискового запроса."""
    query = (message.text or "").strip()
    if not query:
        await message.answer("Введите название блюда.")
        return

    await state.clear()
    meals = await search_by_name(http_session, query)
    if not meals:
        await message.answer(NOT_FOUND_TEXT, reply_markup=main_menu_keyboard())
        return

    if len(meals) == 1:
        full = await lookup_by_id(http_session, str(meals[0]["idMeal"])) or meals[0]
        await send_meal_card(message, full)
        return

    await message.answer(
        f"Найдено рецептов: {len(meals)}. Выберите:",
        reply_markup=search_results_keyboard(meals),
    )


@router.message(F.text == "🎲 Случайный рецепт")
async def btn_random(
    message: Message,
    http_session: aiohttp.ClientSession,
) -> None:
    """Случайный рецепт из TheMealDB."""
    meal = await random_meal(http_session)
    if not meal:
        await message.answer(
            "Не удалось получить рецепт. Попробуйте позже.",
            reply_markup=main_menu_keyboard(),
        )
        return
    await send_meal_card(message, meal)


@router.message(F.text == "❤️ Мои рецепты")
async def btn_favorites(message: Message) -> None:
    """Список избранного пользователя."""
    user_id = message.from_user.id
    favorites = await db.get_favorites(user_id)
    text = format_favorites_list(favorites)
    if not favorites:
        await message.answer(text, reply_markup=main_menu_keyboard())
        return
    await message.answer(
        text,
        parse_mode="HTML",
        reply_markup=favorites_keyboard(favorites),
    )


@router.message(F.text == "📥 Очередь предложений")
async def btn_queue(message: Message) -> None:
    """Показ очереди предложений для Leftover Food."""
    count, titles = get_queue_summary()
    if count == 0:
        text = "📥 Очередь предложений пуста."
    else:
        lines = [f"📥 В очереди: <b>{count}</b> рецепт(ов)\n", "Последние:"]
        for title in titles:
            lines.append(f"• {title}")
        text = "\n".join(lines)
    await message.answer(text, parse_mode="HTML", reply_markup=main_menu_keyboard())


@router.callback_query(F.data.startswith("meal:"))
async def cb_open_meal(
    callback: CallbackQuery,
    http_session: aiohttp.ClientSession,
) -> None:
    """Открыть полную карточку по idMeal."""
    meal_id = callback.data.split(":", 1)[1]
    meal = await lookup_by_id(http_session, meal_id)
    if not meal:
        await callback.answer("Рецепт не найден.", show_alert=True)
        return
    await callback.answer()
    await send_meal_card(callback.message, meal)


@router.callback_query(F.data.startswith("fav:"))
async def cb_favorite(
    callback: CallbackQuery,
    http_session: aiohttp.ClientSession,
) -> None:
    """Добавить рецепт в избранное."""
    meal_id = callback.data.split(":", 1)[1]
    meal = await lookup_by_id(http_session, meal_id)
    if not meal:
        await callback.answer("Рецепт не найден.", show_alert=True)
        return

    added = await db.add_favorite(callback.from_user.id, meal)
    if added:
        await callback.answer("Добавлено в избранное ❤️", show_alert=True)
    else:
        await callback.answer("Этот рецепт уже есть в избранном.", show_alert=True)


@router.callback_query(F.data.startswith("rate:"))
async def cb_rate_menu(callback: CallbackQuery) -> None:
    """Показать кнопки рейтинга."""
    meal_id = callback.data.split(":", 1)[1]
    await callback.answer()
    await callback.message.answer(
        "Выберите рейтинг:",
        reply_markup=rating_keyboard(meal_id),
    )


@router.callback_query(F.data.startswith("rate_set:"))
async def cb_rate_set(
    callback: CallbackQuery,
    http_session: aiohttp.ClientSession,
) -> None:
    """Сохранить выбранный рейтинг."""
    parts = callback.data.split(":")
    meal_id = parts[1]
    rating = int(parts[2])
    user_id = callback.from_user.id

    # Обновляем избранное с полными данными, если рецепт ещё не там
    fav = await db.get_favorite(user_id, meal_id)
    if not fav:
        meal = await lookup_by_id(http_session, meal_id)
        if meal:
            await db.add_favorite(user_id, meal)

    await db.set_rating(user_id, meal_id, rating)
    await callback.answer()
    await callback.message.answer(f"Рейтинг сохранён: {stars(rating)}")


@router.callback_query(F.data.startswith("suggest:"))
async def cb_suggest(
    callback: CallbackQuery,
    http_session: aiohttp.ClientSession,
) -> None:
    """Предложить рецепт для добавления на Leftover Food."""
    meal_id = callback.data.split(":", 1)[1]
    meal = await lookup_by_id(http_session, meal_id)
    if not meal:
        await callback.answer("Рецепт не найден.", show_alert=True)
        return

    title = meal.get("strMeal", "")
    similar = find_similar_recipe(title)
    if similar:
        await callback.answer()
        await callback.message.answer(
            f"Похожий рецепт уже есть в Leftover Food: {similar}",
            reply_markup=main_menu_keyboard(),
        )
        return

    if is_in_queue(meal_id):
        await callback.answer(
            "Этот рецепт уже есть в очереди на проверку.",
            show_alert=True,
        )
        return

    ingredients = extract_ingredients(meal)
    add_to_queue(callback.from_user.id, meal, ingredients)
    await callback.answer("Рецепт добавлен в очередь на проверку ✅", show_alert=True)


@router.callback_query(F.data == "search_more")
async def cb_search_more(callback: CallbackQuery, state: FSMContext) -> None:
    """Вернуться к поиску."""
    await callback.answer()
    await state.set_state(SearchStates.waiting_query)
    await callback.message.answer(
        "Введите название блюда на английском или русском:",
        reply_markup=main_menu_keyboard(),
    )


@router.callback_query(F.data == "main_menu")
async def cb_main_menu(callback: CallbackQuery, state: FSMContext) -> None:
    """Вернуться в главное меню."""
    await state.clear()
    await callback.answer()
    await callback.message.answer(WELCOME_TEXT, reply_markup=main_menu_keyboard())
