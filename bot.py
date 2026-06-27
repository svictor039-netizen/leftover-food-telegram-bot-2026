"""
Точка входа: Leftover Food Recipe Bot 2026.
Telegram-бот для поиска рецептов через TheMealDB API (учебный MVP).
"""

import asyncio
import logging
import sys
from typing import Any, Awaitable, Callable, Dict

import aiohttp
from aiogram import BaseMiddleware, Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import TelegramObject

from src.config import LOG_FILE, LOG_LEVEL, PROJECT_ROOT, TELEGRAM_BOT_TOKEN
from src.database import init_db
from src.handlers import router


class HttpSessionMiddleware(BaseMiddleware):
    """Пробрасывает aiohttp-сессию в обработчики."""

    def __init__(self, session: aiohttp.ClientSession) -> None:
        self.session = session

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        data["http_session"] = self.session
        return await handler(event, data)


def setup_logging() -> None:
    """Настройка логирования в файл и консоль."""
    log_dir = PROJECT_ROOT / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    level = getattr(logging, LOG_LEVEL.upper(), logging.INFO)
    fmt = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"

    handlers: list[logging.Handler] = [
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ]
    logging.basicConfig(level=level, format=fmt, handlers=handlers)
    logging.getLogger("aiogram").setLevel(logging.WARNING)


async def main() -> None:
    """Запуск бота: БД, HTTP-сессия, polling."""
    if not TELEGRAM_BOT_TOKEN or TELEGRAM_BOT_TOKEN == "put_your_telegram_bot_token_here":
        print("Ошибка: задайте TELEGRAM_BOT_TOKEN в файле .env")
        sys.exit(1)

    setup_logging()
    logger = logging.getLogger(__name__)

    # Папки data и logs
    (PROJECT_ROOT / "data").mkdir(parents=True, exist_ok=True)
    queue_file = PROJECT_ROOT / "data" / "themealdb_import_queue.json"
    if not queue_file.exists():
        queue_file.write_text("[]", encoding="utf-8")

    await init_db()

    bot = Bot(
        token=TELEGRAM_BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)

    async with aiohttp.ClientSession() as session:
        dp.update.middleware(HttpSessionMiddleware(session))
        logger.info("Бот запущен — Leftover Food Recipe Bot 2026")
        try:
            await dp.start_polling(bot)
        finally:
            logger.info("Бот остановлен")


if __name__ == "__main__":
    asyncio.run(main())
