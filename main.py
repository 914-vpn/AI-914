
import asyncio
import logging

from aiogram import Bot, Dispatcher

from config import TELEGRAM_TOKEN
from database import init_database
from handlers import router


async def main():
    if not TELEGRAM_TOKEN:
        raise RuntimeError(
            "Не задан TELEGRAM_TOKEN. "
            "Добавь его в переменные окружения."
        )

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )

    await init_database()

    bot = Bot(token=TELEGRAM_TOKEN)
    dispatcher = Dispatcher()

    dispatcher.include_router(router)

    try:
        logging.info("AI 914 запускается...")
        await dispatcher.start_polling(bot)

    finally:
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logging.info("AI 914 остановлен.")
