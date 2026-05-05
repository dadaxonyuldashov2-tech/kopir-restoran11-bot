from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from config import t, ADMIN_ID
from database import (
    get_tables, get_table, get_categories, get_products_by_category, get_product,
    create_reservation, get_setting, set_user_phone
)
from keyboards.user_kb import (
    tables_keyboard, dates_keyboard, times_keyboard, yes_no_keyboard,
    payment_percent_keyboard, phone_keyboard, location_keyboard,
    categories_keyboard, products_keyboard, product_detail_keyboard,
    cart_keyboard, back_keyboard
)
from keyboards.admin_kb import reservation_confirm_keyboard

router = Router()

# ========================
# BRON FSM HOLATLARI
# ========================

class ReservationStates(StatesGroup):
    choosing_table = State()
    entering_people = State()
    choosing_date = State()
    choosing_time = State()
    asking_food = State()
    choosing_food_category = State()
    choosing_food_product = State()
    choosing_payment = State()
    entering_phone = State()
    sending_receipt = State()

# ========================
# BRON OCHISH
# ========================

@router.callback_query(F.data == "open_reservation")
async def open_reservation(callback: CallbackQuery, state: FSMContext, lang: str):
    """Bron qilish oqimini boshlash"""
    tables = await get_tables()
    if not tables:
        await callback.answer(t(lang, "no_tables"), show_alert=True)
        return

    await state.set_state(ReservationStates.choosing_table)
    await callback.message.edit_text(
        t(lang, "choose_table"),
        reply_markup=tables_keyboard(tables, lang)
    )
    await callback.answer()

# ========================
# STOL TANLASH
# ========================

@router.callback_query(F.data.startswith("table_"))
async def choose_table(callback: CallbackQuery, state: FSMContext, lang: str):
    """Stol tanlash"""
    # Reservation state ichida bo'lgandagina ishlaydi
    current_state = await state.get_state()
    if current_state != ReservationStates.choosing_table:
        return

    table_id = int(callback.data.split("_")[1])
    table = await get_table(table_id)

    await state.update_data(table_id=table_id, table_capacity=table["capacity"], table_number=table["number"])
    await state.set_state(ReservationStates.entering_people)

    text = (
        f"🪑 Stol #{table['number']} ({table['capacity']} kishilik)\n\n"
        if lang == "uz" else
        f"🪑 Стол #{table['number']} (на {table['capacity']} человек)\n\n"
    ) + t(lang, "enter_people_count")

    await callback.message.edit_text(text, reply_markup=back_keyboard(lang, "open_reservation"))
    await callback.answer()

# ========================
# ODAM SONI KIRITISH
# ========================

@router.message(ReservationStates.entering_people)
async def enter_people(message: Message, state: FSMContext, lang: str):
    """Odam sonini kiritish"""
    try:
        count = int(message.text.strip())
        if count <= 0:
            raise ValueError
    except ValueError:
        await message.answer(t(lang, "invalid_number"))
        return

    data = await state.get_data()
    capacity = data.get("table_capacity", 0)
    if count > capacity:
        await message.answer(t(lang, "people_count_error"))
        return

    await state.update_data(people_count=count)
    await state.set_state(ReservationStates.choosing_date)
    await message.answer(t(lang, "choose_date"), reply_markup=dates_keyboard(lang))

# ========================
# SANA TANLASH
# ========================

@router.callback_query(F.data == "res_choose_date")
async def back_to_dates(callback: CallbackQuery, state: FSMContext, lang: str):
    await state.set_state(ReservationStates.choosing_date)
    await callback.message.edit_text(t(lang, "choose_date"), reply_markup=dates_keyboard(lang))
    await callback.answer()

@router.callback_query(F.data.startswith("resdate_"))
async def choose_date(callback: CallbackQuery, state: FSMContext, lang: str):
    """Sana tanlash"""
    date_str = callback.data.split("_")[1]
    await state.update_data(reservation_date=date_str)
    await state.set_state(ReservationStates.choosing_time)
    await callback.message.edit_text(t(lang, "choose_time"), reply_markup=times_keyboard(lang))
    await callback.answer()

# ========================
# VAQT TANLASH
# ========================

@router.callback_query(F.data.startswith("restime_"))
async def choose_time(callback: CallbackQuery, state: FSMContext, lang: str):
    """Vaqt tanlash"""
    time_str = callback.data.split("_")[1]
    await state.update_data(reservation_time=time_str)
    await state.set_state(ReservationStates.asking_food)

    await callback.message.edit_text(
        t(lang, "order_food_question"),
        reply_markup=yes_no_keyboard(lang)
    )
    await callback.answer()

# ========================
# TAOM BUYURTMA QILISH YO'Q'MI?
# ========================

@router.callback_query(F.data == "res_food_yes")
async def res_food_yes(callback: CallbackQuery, state: FSMContext, lang: str):
    """Ha - taom buyurtma qilish"""
    categories = await get_categories()
    if not categories:
        await callback.answer("Kategoriyalar yo'q", show_alert=True)
        return
    await state.update_data(res_cart={})
    await state.set_state(ReservationStates.choosing_food_category)
    await callback.message.edit_text(
        t(lang, "categories"),
        reply_markup=categories_keyboard(categories, lang, back_cb="res_food_back")
    )
    await callback.answer()

@router.callback_query(F.data == "res_food_no")
async def res_food_no(callback: CallbackQuery, state: FSMContext, lang: str):
    """Yo'q - to'lov bosqichiga o'tish (taom yo'q bo'lganda to'lov so'ralmaydi)"""
    await state.update_data(res_cart={}, total=0, payment_percent=0, payment_amount=0)
    await go_to_phone(callback, state, lang)
    await callback.answer()

@router.callback_query(F.data == "res_food_back")
async def res_food_back(callback: CallbackQuery, state: FSMContext, lang: str):
    await state.set_state(ReservationStates.asking_food)
    await callback.message.edit_text(
        t(lang, "order_food_question"),
        reply_markup=yes_no_keyboard(lang)
    )
    await callback.answer()

# ========================
# TAOM KATEGORIYASI VA MAHSULOTLAR
# ========================

@router.callback_query(ReservationStates.choosing_food_category, F.data.startswith("cat_"))
async def res_choose_category(callback: CallbackQuery, state: FSMContext, lang: str):
    category_id = int(callback.data.split("_")[1])
    products = await get_products_by_category(category_id)
    await state.update_data(res_current_category=category_id)
    await state.set_state(ReservationStates.choosing_food_product)
    await callback.message.edit_text(
        t(lang, "products"),
        reply_markup=products_keyboard(products, lang, category_id)
    )
    await callback.answer()

@router.callback_query(ReservationStates.choosing_food_product, F.data == "delivery_cat_back")
async def res_back_to_categories(callback: CallbackQuery, state: FSMContext, lang: str):
    categories = await get_categories()
    await state.set_state(ReservationStates.choosing_food_category)
    await callback.message.edit_text(
        t(lang, "categories"),
        reply_markup=categories_keyboard(categories, lang, back_cb="res_food_back")
    )
    await callback.answer()

@router.callback_query(ReservationStates.choosing_food_product, F.data.startswith("product_"))
async def res_view_product(callback: CallbackQuery, state: FSMContext, lang: str):
    product_id = int(callback.data.split("_")[1])
    product = await get_product(product_id)
    data = await state.get_data()
    category_id = data.get("res_current_category", 0)

    name = product["name_uz"] if lang == "uz" else product["name_ru"]
    desc = (product["description_uz"] if lang == "uz" else product["description_ru"]) or ""
    text = f"<b>{name}</b>\n\n{desc}\n\n💰 {product['price']:,} so'm"

    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t(lang, "add_to_cart"), callback_data=f"resaddcart_{product_id}")],
        [InlineKeyboardButton(text=t(lang, "back"), callback_data=f"rescat_{category_id}")],
    ])

    if product["photo_id"]:
        await callback.message.answer_photo(photo=product["photo_id"], caption=text, reply_markup=kb, parse_mode="HTML")
        await callback.message.delete()
    else:
        await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    await callback.answer()

@router.callback_query(ReservationStates.choosing_food_product, F.data.startswith("rescat_"))
async def res_back_to_cat_products(callback: CallbackQuery, state: FSMContext, lang: str):
    category_id = int(callback.data.split("_")[1])
    products = await get_products_by_category(category_id)
    await callback.message.edit_text(t(lang, "products"), reply_markup=products_keyboard(products, lang, category_id))
    await callback.answer()

@router.callback_query(F.data.startswith("resaddcart_"))
async def res_add_to_cart(callback: CallbackQuery, state: FSMContext, lang: str):
    product_id = int(callback.data.split("_")[1])
    product = await get_product(product_id)
    data = await state.get_data()
    res_cart = data.get("res_cart", {})

    key = str(product_id)
    if key in res_cart:
        res_cart[key]["quantity"] += 1
    else:
        res_cart[key] = {
            "product_id": product_id,
            "name_uz": product["name_uz"],
            "name_ru": product["name_ru"],
            "price": product["price"],
            "quantity": 1
        }

    await state.update_data(res_cart=res_cart)
    await callback.answer(f"✅ {product['name_uz']} qo'shildi!" if lang == "uz" else f"✅ {product['name_ru']} добавлен!")

    # Savatni ko'rsatish
    total = sum(i["price"] * i["quantity"] for i in res_cart.values())
    lines = [t(lang, "cart") + "\n"]
    for item in res_cart.values():
        name = item["name_uz"] if lang == "uz" else item["name_ru"]
        subtotal = item["price"] * item["quantity"]
        lines.append(f"• {name} x{item['quantity']} = {subtotal:,} so'm")
    lines.append(f"\n{t(lang, 'total')} {total:,} so'm")

    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t(lang, "add_more"), callback_data="res_food_yes")],
        [InlineKeyboardButton(text=t(lang, "order_btn"), callback_data="res_proceed_payment")],
    ])
    try:
        await callback.message.edit_text("\n".join(lines), reply_markup=kb)
    except Exception:
        await callback.message.answer("\n".join(lines), reply_markup=kb)

# ========================
# TO'LOV FOIZI TANLASH
# ========================

@router.callback_query(F.data == "res_proceed_payment")
async def res_proceed_payment(callback: CallbackQuery, state: FSMContext, lang: str):
    data = await state.get_data()
    res_cart = data.get("res_cart", {})
    total = sum(i["price"] * i["quantity"] for i in res_cart.values())

    await state.update_data(total=total)
    await state.set_state(ReservationStates.choosing_payment)
    await callback.message.edit_text(
        t(lang, "choose_payment"),
        reply_markup=payment_percent_keyboard(lang, total)
    )
    await callback.answer()

@router.callback_query(ReservationStates.choosing_payment, F.data.startswith("respay_"))
async def choose_payment(callback: CallbackQuery, state: FSMContext, lang: str):
    percent = int(callback.data.split("_")[1])  # 50 yoki 100
    data = await state.get_data()
    total = data.get("total", 0)
    payment_amount = total * percent // 100

    await state.update_data(payment_percent=percent, payment_amount=payment_amount)
    await go_to_phone(callback, state, lang)
    await callback.answer()

# ========================
# TELEFON QABUL QILISH
# ========================

async def go_to_phone(callback: CallbackQuery, state: FSMContext, lang: str):
    """Telefon kiritish bosqichiga o'tish"""
    await state.set_state(ReservationStates.entering_phone)
    await callback.message.answer(t(lang, "send_phone"), reply_markup=phone_keyboard(lang))

@router.message(ReservationStates.entering_phone, F.contact)
async def res_get_phone(message: Message, state: FSMContext, lang: str):
    phone = message.contact.phone_number
    await state.update_data(phone=phone)
    await set_user_phone(message.from_user.id, phone)

    data = await state.get_data()
    res_cart = data.get("res_cart", {})
    total = data.get("total", 0)
    payment_percent = data.get("payment_percent", 0)
    payment_amount = data.get("payment_amount", 0)

    card_number = await get_setting("card_number")
    card_owner = await get_setting("card_owner")

    # Umumiy hisob matnini tayyorlash
    lines = []
    for item in res_cart.values():
        name = item["name_uz"] if lang == "uz" else item["name_ru"]
        subtotal = item["price"] * item["quantity"]
        lines.append(f"• {name} x{item['quantity']} = {subtotal:,} so'm")

    food_text = "\n".join(lines) if lines else ("Taom yo'q" if lang == "uz" else "Без еды")

    if payment_amount > 0:
        pay_text = f"\n💳 To'lov ({payment_percent}%): {payment_amount:,} so'm"
    else:
        pay_text = ""

    text = (
        f"{food_text}\n"
        f"💰 {t(lang, 'total')} {total:,} so'm{pay_text}\n\n"
        + t(lang, "payment_info", card=card_number, owner=card_owner)
    )

    await state.set_state(ReservationStates.sending_receipt)
    await message.answer(text, reply_markup=ReplyKeyboardRemove())

# ========================
# CHEK QABUL QILISH VA ADMINGA YUBORISH
# ========================

@router.message(ReservationStates.sending_receipt, F.photo)
async def res_get_receipt(message: Message, state: FSMContext, lang: str, bot: Bot):
    receipt_photo_id = message.photo[-1].file_id
    data = await state.get_data()

    table_id = data.get("table_id")
    table_number = data.get("table_number")
    table_capacity = data.get("table_capacity")
    people_count = data.get("people_count")
    reservation_date = data.get("reservation_date")
    reservation_time = data.get("reservation_time")
    res_cart = data.get("res_cart", {})
    total = data.get("total", 0)
    payment_percent = data.get("payment_percent", 0)
    payment_amount = data.get("payment_amount", 0)
    phone = data.get("phone", "")

    items = [
        {"product_id": v["product_id"], "quantity": v["quantity"], "price": v["price"]}
        for v in res_cart.values()
    ]

    # Bronni bazaga saqlash
    res_id = await create_reservation(
        user_id=message.from_user.id,
        table_id=table_id,
        phone=phone,
        people_count=people_count,
        date=reservation_date,
        time=reservation_time,
        total_amount=total,
        payment_percent=payment_percent,
        payment_amount=payment_amount,
        receipt_photo_id=receipt_photo_id,
        items=items
    )

    # Adminga xabar
    username = f"@{message.from_user.username}" if message.from_user.username else message.from_user.full_name
    order_lines = []
    for item in res_cart.values():
        subtotal = item["price"] * item["quantity"]
        order_lines.append(f"  - {item['name_uz']} x{item['quantity']} = {subtotal:,} so'm")

    food_part = "\n🍽️ Buyurtma:\n" + "\n".join(order_lines) if order_lines else ""
    pay_part = f"\n💳 To'lov: {payment_percent}% = {payment_amount:,} so'm" if payment_amount > 0 else ""

    # Sanani formatlash
    from datetime import datetime
    try:
        d = datetime.strptime(reservation_date, "%Y-%m-%d")
        date_formatted = d.strftime("%d.%m.%Y")
    except Exception:
        date_formatted = reservation_date

    admin_text = (
        f"🆕 Yangi bron #{res_id}\n"
        f"👤 Mijoz: {username}\n"
        f"📞 Tel: {phone}\n"
        f"🪑 Stol: #{table_number} ({table_capacity} kishilik)\n"
        f"👥 Odam soni: {people_count}\n"
        f"📅 Sana: {date_formatted}\n"
        f"🕐 Vaqt: {reservation_time}"
        f"{food_part}\n"
        f"💰 Jami: {total:,} so'm"
        f"{pay_part}\n"
        f"🧾 Chek: ↓"
    )

    from keyboards.admin_kb import reservation_confirm_keyboard
    await bot.send_photo(
        chat_id=ADMIN_ID,
        photo=receipt_photo_id,
        caption=admin_text,
        reply_markup=reservation_confirm_keyboard(res_id)
    )

    await message.answer(t(lang, "reservation_received"))
    await state.clear()
