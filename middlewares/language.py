from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery
from database import get_user_language

class LanguageMiddleware(BaseMiddleware):
    """Foydalanuvchi tilini middleware orqali yuklaydigan sinf"""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        # Foydalanuvchi ID sini olish
        user_id = None
        if isinstance(event, Message) and event.from_user:
            user_id = event.from_user.id
        elif isinstance(event, CallbackQuery) and event.from_user:
            user_id = event.from_user.id

        # Tilni yuklash va data ga qo'shish
        if user_id:
            lang = await get_user_language(user_id)
            data["lang"] = lang
        else:
            data["lang"] = "uz"

        return await handler(event, data)
