from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from config import t, ADMIN_ID
from database import (
    get_categories, get_products_by_category, get_product,
    create_order, get_setting, set_user_phone
)
from keyboards.user_kb import (
    categories_keyboard, products_keyboard, product_detail_keyboard,
    cart_keyboard, phone_keyboard, location_keyboard, back_keyboard
)
from keyboards.admin_kb import order_confirm_keyboard

router = Router()

# ========================
# DELIVERY FSM HOLATLARI
# ========================

class DeliveryStates(StatesGroup):
    choosing_category = State()
    choosing_product = State()
    viewing_cart = State()
    entering_phone = State()
    sending_location = State()
    sending_receipt = State()

# ========================
# YETKAZIB BERISH OCHISH
# ========================

@router.callback_query(F.data == "open_delivery")
async def open_delivery(callback: CallbackQuery, state: FSMContext, lang: str):
    """Yetkazib berish menyusini ochish"""
    categories = await get_categories()
    if not categories:
        await callback.answer(
            "Kategoriyalar yo'q" if lang == "uz" else "Нет категорий",
            show_alert=True
        )
        return

    await state.set_state(DeliveryStates.choosing_category)
    await callback.message.edit_text(
        t(lang, "categories"),
        reply_markup=categories_keyboard(categories, lang)
    )
    await callback.answer()

# ========================
# KATEGORIYA TANLASH
# ========================

@router.callback_query(F.data.startswith("cat_"))
async def choose_category(callback: CallbackQuery, state: FSMContext, lang: str):
    """Kategoriya tanlash va mahsulotlarni ko'rsatish"""
    category_id = int(callback.data.split("_")[1])
    products = await get_products_by_category(category_id)

    await state.update_data(current_category_id=category_id)

    if not products:
        await callback.answer(
            "Bu kategoriyada taom yo'q" if lang == "uz" else "В этой категории нет блюд",
            show_alert=True
        )
        return

    await state.set_state(DeliveryStates.choosing_product)
    await callback.message.edit_text(
        t(lang, "products"),
        reply_markup=products_keyboard(products, lang, category_id)
    )
    await callback.answer()

# ========================
# KATEGORIYALARGA QAYTISH
# ========================

@router.callback_query(F.data == "delivery_cat_back")
async def back_to_categories(callback: CallbackQuery, state: FSMContext, lang: str):
    categories = await get_categories()
    await state.set_state(DeliveryStates.choosing_category)
    await callback.message.edit_text(
        t(lang, "categories"),
        reply_markup=categories_keyboard(categories, lang)
    )
    await callback.answer()

# ========================
# MAHSULOT TANLASH
# ========================

@router.callback_query(F.data.startswith("product_"))
async def view_product(callback: CallbackQuery, state: FSMContext, lang: str):
    """Mahsulot haqida ma'lumot ko'rsatish"""
    product_id = int(callback.data.split("_")[1])
    product = await get_product(product_id)

    if not product:
        await callback.answer("Mahsulot topilmadi" if lang == "uz" else "Товар не найден")
        return

    data = await state.get_data()
    category_id = data.get("current_category_id", 0)

    name = product["name_uz"] if lang == "uz" else product["name_ru"]
    desc = product["description_uz"] if lang == "uz" else product["description_ru"]
    desc = desc or ""

    text = f"<b>{name}</b>\n\n{desc}\n\n💰 {product['price']:,} so'm"

    kb = product_detail_keyboard(lang, product_id, category_id)

    # Rasm bor bo'lsa rasm bilan yuborish
    if product["photo_id"]:
        await callback.message.answer_photo(
            photo=product["photo_id"],
            caption=text,
            reply_markup=kb,
            parse_mode="HTML"
        )
        await callback.message.delete()
    else:
        await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")

    await callback.answer()

# ========================
# SAVATGA QO'SHISH
# ========================

@router.callback_query(F.data.startswith("addcart_"))
async def add_to_cart(callback: CallbackQuery, state: FSMContext, lang: str):
    """Mahsulotni savatga qo'shish"""
    product_id = int(callback.data.split("_")[1])
    product = await get_product(product_id)

    if not product:
        await callback.answer("Xato yuz berdi" if lang == "uz" else "Ошибка")
        return

    # Savatni olish
    data = await state.get_data()
    cart = data.get("cart", {})

    # Savatga qo'shish
    key = str(product_id)
    if key in cart:
        cart[key]["quantity"] += 1
    else:
        cart[key] = {
            "product_id": product_id,
            "name_uz": product["name_uz"],
            "name_ru": product["name_ru"],
            "price": product["price"],
            "quantity": 1
        }

    await state.update_data(cart=cart)
    await callback.answer(
        f"✅ {product['name_uz']} savatga qo'shildi!" if lang == "uz"
        else f"✅ {product['name_ru']} добавлен в корзину!"
    )

    # Savatni ko'rsatish
    await show_cart_message(callback, lang, cart)

async def show_cart_message(callback: CallbackQuery, lang: str, cart: dict):
    """Savat mazmunini ko'rsatish"""
    if not cart:
        await callback.message.edit_text(t(lang, "cart_empty"), reply_markup=back_keyboard(lang))
        return

    total = 0
    lines = [t(lang, "cart") + "\n"]
    for item in cart.values():
        name = item["name_uz"] if lang == "uz" else item["name_ru"]
        subtotal = item["price"] * item["quantity"]
        total += subtotal
        lines.append(f"• {name} x{item['quantity']} = {subtotal:,} so'm")

    lines.append(f"\n{t(lang, 'total')} {total:,} so'm")
    text = "\n".join(lines)

    try:
        await callback.message.edit_text(text, reply_markup=cart_keyboard(lang))
    except Exception:
        await callback.message.answer(text, reply_markup=cart_keyboard(lang))

# ========================
# BUYURTMA BERISH - TELEFON
# ========================

@router.callback_query(F.data == "checkout")
async def checkout_start(callback: CallbackQuery, state: FSMContext, lang: str):
    """Buyurtma berish jarayonini boshlash"""
    data = await state.get_data()
    cart = data.get("cart", {})

    if not cart:
        await callback.answer(t(lang, "cart_empty"), show_alert=True)
        return

    await state.set_state(DeliveryStates.entering_phone)
    await callback.message.answer(
        t(lang, "send_phone"),
        reply_markup=phone_keyboard(lang)
    )
    await callback.answer()

@router.message(DeliveryStates.entering_phone, F.contact)
async def get_phone(message: Message, state: FSMContext, lang: str):
    """Telefon raqamini qabul qilish"""
    phone = message.contact.phone_number
    await state.update_data(phone=phone)
    await set_user_phone(message.from_user.id, phone)

    await state.set_state(DeliveryStates.sending_location)
    await message.answer(
        t(lang, "send_location"),
        reply_markup=location_keyboard(lang)
    )

# ========================
# JOYLASHUV QABUL QILISH
# ========================

@router.message(DeliveryStates.sending_location, F.location)
async def get_location(message: Message, state: FSMContext, lang: str):
    """Joylashuvni qabul qilish va to'lov ma'lumotlarini ko'rsatish"""
    lat = message.location.latitude
    lon = message.location.longitude
    await state.update_data(latitude=lat, longitude=lon)

    # Karta ma'lumotlarini olish
    card_number = await get_setting("card_number")
    card_owner = await get_setting("card_owner")

    # Savat va jami summani ko'rsatish
    data = await state.get_data()
    cart = data.get("cart", {})
    total = sum(i["price"] * i["quantity"] for i in cart.values())

    lines = []
    for item in cart.values():
        name = item["name_uz"] if lang == "uz" else item["name_ru"]
        subtotal = item["price"] * item["quantity"]
        lines.append(f"• {name} x{item['quantity']} = {subtotal:,} so'm")

    order_text = "\n".join(lines)
    payment_text = t(lang, "payment_info", card=card_number, owner=card_owner)

    text = f"{order_text}\n\n💰 {t(lang, 'total')} {total:,} so'm\n\n{payment_text}"

    await state.update_data(total=total)
    await state.set_state(DeliveryStates.sending_receipt)
    await message.answer(text, reply_markup=ReplyKeyboardRemove())

# ========================
# CHEK QABUL QILISH
# ========================

@router.message(DeliveryStates.sending_receipt, F.photo)
async def get_receipt(message: Message, state: FSMContext, lang: str, bot: Bot):
    """To'lov chekini qabul qilish va adminga yuborish"""
    receipt_photo_id = message.photo[-1].file_id
    data = await state.get_data()

    cart = data.get("cart", {})
    phone = data.get("phone", "")
    lat = data.get("latitude")
    lon = data.get("longitude")
    total = data.get("total", 0)

    # Buyurtma elementlari
    items = [
        {"product_id": v["product_id"], "quantity": v["quantity"], "price": v["price"]}
        for v in cart.values()
    ]

    # Buyurtmani bazaga saqlash
    order_id = await create_order(
        user_id=message.from_user.id,
        phone=phone,
        latitude=lat,
        longitude=lon,
        total_amount=total,
        receipt_photo_id=receipt_photo_id,
        items=items
    )

    # Adminga xabar yuborish
    username = f"@{message.from_user.username}" if message.from_user.username else message.from_user.full_name
    order_lines = []
    for item in cart.values():
        subtotal = item["price"] * item["quantity"]
        order_lines.append(f"  - {item['name_uz']} x{item['quantity']} = {subtotal:,} so'm")

    admin_text = (
        f"🆕 Yangi buyurtma #{order_id}\n"
        f"👤 Mijoz: {username}\n"
        f"📞 Tel: {phone}\n"
        f"📍 Joylashuv: 📎\n"
        f"🛒 Buyurtma:\n" + "\n".join(order_lines) +
        f"\n💰 Jami: {total:,} so'm"
    )

    # Adminga chek rasmini yuborish
    await bot.send_photo(
        chat_id=ADMIN_ID,
        photo=receipt_photo_id,
        caption=admin_text,
        reply_markup=order_confirm_keyboard(order_id)
    )

    # Joylashuvni adminga alohida yuborish
    if lat and lon:
        await bot.send_location(chat_id=ADMIN_ID, latitude=lat, longitude=lon)

    # Foydalanuvchiga tasdiqlash
    await message.answer(t(lang, "order_received"))

    # FSM tozalash
    await state.clear()
