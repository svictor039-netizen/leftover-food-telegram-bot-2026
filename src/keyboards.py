"""Клавиатуры бота: главное меню, карточка, рейтинг, списки."""

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup

# Главное меню (reply-клавиатура)
MAIN_MENU_BUTTONS = [
    [KeyboardButton(text="🔍 Найти рецепт")],
    [KeyboardButton(text="🎲 Случайный рецепт")],
    [KeyboardButton(text="❤️ Мои рецепты")],
    [KeyboardButton(text="📥 Очередь предложений")],
    [KeyboardButton(text="ℹ️ Помощь")],
]


def main_menu_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура главного меню."""
    return ReplyKeyboardMarkup(
        keyboard=MAIN_MENU_BUTTONS,
        resize_keyboard=True,
    )


def meal_card_keyboard(meal_id: str) -> InlineKeyboardMarkup:
    """Кнопки под карточкой рецепта."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="❤️ В избранное", callback_data=f"fav:{meal_id}"),
                InlineKeyboardButton(text="⭐ Оценить", callback_data=f"rate:{meal_id}"),
            ],
            [
                InlineKeyboardButton(
                    text="➕ Предложить добавить на Leftover Food",
                    callback_data=f"suggest:{meal_id}",
                ),
            ],
            [
                InlineKeyboardButton(text="🔎 Искать ещё", callback_data="search_more"),
                InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu"),
            ],
        ]
    )


def rating_keyboard(meal_id: str) -> InlineKeyboardMarkup:
    """Кнопки рейтинга 1–5 звёзд."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="⭐1", callback_data=f"rate_set:{meal_id}:1"),
                InlineKeyboardButton(text="⭐2", callback_data=f"rate_set:{meal_id}:2"),
                InlineKeyboardButton(text="⭐3", callback_data=f"rate_set:{meal_id}:3"),
            ],
            [
                InlineKeyboardButton(text="⭐4", callback_data=f"rate_set:{meal_id}:4"),
                InlineKeyboardButton(text="⭐5", callback_data=f"rate_set:{meal_id}:5"),
            ],
        ]
    )


def search_results_keyboard(meals: list[dict]) -> InlineKeyboardMarkup:
    """Список кнопок с названиями найденных рецептов (до 10)."""
    buttons = [
        [
            InlineKeyboardButton(
                text=meal.get("strMeal", "Рецепт")[:60],
                callback_data=f"meal:{meal.get('idMeal')}",
            )
        ]
        for meal in meals[:10]
    ]
    buttons.append(
        [InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")]
    )
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def favorites_keyboard(favorites: list[dict]) -> InlineKeyboardMarkup:
    """Кнопки «Открыть карточку» для каждого избранного."""
    buttons = [
        [
            InlineKeyboardButton(
                text=f"📖 {fav.get('title', 'Рецепт')[:40]}",
                callback_data=f"meal:{fav.get('meal_id')}",
            )
        ]
        for fav in favorites[:20]
    ]
    buttons.append(
        [InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")]
    )
    return InlineKeyboardMarkup(inline_keyboard=buttons)
