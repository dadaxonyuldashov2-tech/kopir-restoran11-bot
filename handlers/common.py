from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from config import t
from database import create_or_update_user, set_user_language
from keyboards.user_kb import lang_keyboard, main_menu_keyboard

router = Router()

# ========================
# /START BUYRUG'I
# ========================

@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext, lang: str):
    """Botni ishga tushirish va til tanlash"""
    # FSM holatini tozalash
    await state.clear()

    # Foydalanuvchini bazaga saqlash
    await create_or_update_user(
        telegram_id=message.from_user.id,
        username=message.from_user.username or "",
        full_name=message.from_user.full_name or ""
    )

    # Til tanlash klaviaturasini ko'rsatish
    await message.answer(
        "🌐 Tilni tanlang / Выберите язык:",
        reply_markup=lang_keyboard()
    )

# ========================
# TIL TANLASH
# ========================

@router.callback_query(F.data.in_(["lang_uz", "lang_ru"]))
async def choose_language(callback: CallbackQuery, state: FSMContext):
    """Foydalanuvchi tilni tanlaganda"""
    lang = callback.data.split("_")[1]  # "lang_uz" -> "uz"

    # Tilni bazaga saqlash
    await set_user_language(callback.from_user.id, lang)

    # Tasdiqlash xabari
    confirmation = "✅ O'zbek tili tanlandi!" if lang == "uz" else "✅ Выбран русский язык!"
    await callback.message.edit_text(confirmation)

    # Asosiy menyuni ko'rsatish
    await callback.message.answer(
        t(lang, "main_menu"),
        reply_markup=main_menu_keyboard(lang)
    )
    await callback.answer()

# ========================
# ASOSIY MENYU
# ========================

@router.callback_query(F.data == "main_menu")
async def show_main_menu(callback: CallbackQuery, state: FSMContext, lang: str):
    """Asosiy menyuni ko'rsatish"""
    await state.clear()
    await callback.message.edit_text(
        t(lang, "main_menu"),
        reply_markup=main_menu_keyboard(lang)
    )
    await callback.answer()

# ========================
# MENYU (ko'rish uchun)
# ========================

@router.callback_query(F.data == "open_menu")
async def open_menu(callback: CallbackQuery, lang: str):
    """Menyu ko'rish - delivery oqimiga yo'naltirish"""
    from database import get_categories
    from keyboards.user_kb import categories_keyboard

    categories = await get_categories()
    if not categories:
        await callback.answer("Menyu bo'sh" if lang == "uz" else "Меню пусто", show_alert=True)
        return

    await callback.message.edit_text(
        t(lang, "categories"),
        reply_markup=categories_keyboard(categories, lang)
    )
    await callback.answer()

# ========================
# MENING BUYURTMALARIM
# ========================

@router.callback_query(F.data == "my_orders")
async def my_orders(callback: CallbackQuery, lang: str):
    """Foydalanuvchining buyurtmalari"""
    from database import get_user_orders, get_user_reservations
    from config import t as txt

    orders = await get_user_orders(callback.from_user.id)
    reservations = await get_user_reservations(callback.from_user.id)

    if not orders and not reservations:
        await callback.answer(t(lang, "no_orders"), show_alert=True)
        return

    status_map = {
        "pending": t(lang, "order_status_pending"),
        "confirmed": t(lang, "order_status_confirmed"),
        "cancelled": t(lang, "order_status_cancelled"),
    }

    text = ""

    if orders:
        text += "📦 <b>Buyurtmalar:</b>\n" if lang == "uz" else "📦 <b>Заказы:</b>\n"
        for order in orders:
            status = status_map.get(order["status"], order["status"])
            text += f"#{order['id']} - {order['total_amount']:,} so'm - {status}\n"

    if reservations:
        text += "\n🪑 <b>Bronlar:</b>\n" if lang == "uz" else "\n🪑 <b>Бронирования:</b>\n"
        for res in reservations:
            status = status_map.get(res["status"], res["status"])
            text += f"#{res['id']} - {res['reservation_date']} {res['reservation_time']} - {status}\n"

    from keyboards.user_kb import back_keyboard
    await callback.message.edit_text(text, reply_markup=back_keyboard(lang), parse_mode="HTML")
    await callback.answer()
