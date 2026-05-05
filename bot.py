import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN
from database import create_tables
from middlewares.language import LanguageMiddleware

# Handlerlarni import qilish
from handlers import common, delivery, reservation, admin

# ========================
# LOGGING SOZLASH
# ========================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# ========================
# BOT VA DISPATCHER
# ========================

async def main():
    """Asosiy botni ishga tushirish funksiyasi"""
    # Bazani yaratish
    await create_tables()
    logger.info("✅ Database jadvallar yaratildi")

    # Bot yaratish
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )

    # Dispatcher yaratish (xotira saqlash bilan)
    dp = Dispatcher(storage=MemoryStorage())

    # Middleware qo'shish
    dp.message.middleware(LanguageMiddleware())
    dp.callback_query.middleware(LanguageMiddleware())

    # Routerlarni ro'yxatdan o'tkazish
    # Admin router birinchi bo'lishi kerak
    dp.include_router(admin.router)
    dp.include_router(common.router)
    dp.include_router(delivery.router)
    dp.include_router(reservation.router)

    # Eski webhooklarni o'chirish
    await bot.delete_webhook(drop_pending_updates=True)

    logger.info("🚀 Ko'pir Restoran boti ishga tushdi!")

    # Polling boshlanish
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())
