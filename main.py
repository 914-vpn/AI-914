
import asyncio
import logging

from aiogram import Bot, Dispatcher

from config import TELEGRAM_TOKEN
from database import init_database
from handlers import router


async def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
    )

    if not TELEGRAM_TOKEN:
        raise RuntimeError(
            "Не найден TELEGRAM_TOKEN. "
            "Добавь его в переменные окружения."
        )

    await init_database()

    bot = Bot(token=TELEGRAM_TOKEN)
    dp = Dispatcher()

    dp.include_router(router)

    logging.info("AI 914 запускается...")

    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
