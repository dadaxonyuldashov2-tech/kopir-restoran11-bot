from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from config import ADMIN_ID
from database import (
    get_categories, add_category, delete_category,
    get_all_products, get_product, add_product, delete_product, toggle_product_availability,
    get_all_tables, add_table, delete_table,
    get_pending_orders, get_order, get_order_items, update_order_status,
    get_pending_reservations, get_reservation, get_reservation_items, update_reservation_status,
    get_setting, set_setting, get_user
)
from keyboards.admin_kb import (
    admin_main_keyboard, admin_menu_keyboard, admin_tables_keyboard,
    admin_settings_keyboard, admin_categories_keyboard, admin_products_keyboard,
    admin_tables_list_keyboard, admin_back_keyboard
)

router = Router()

# ========================
# ADMIN FILTRI
# ========================

def is_admin(user_id: int) -> bool:
    return user_id == ADMIN_ID

# ========================
# ADMIN FSM HOLATLARI
# ========================

class AdminStates(StatesGroup):
    # Kategoriya
    adding_cat_name_uz = State()
    adding_cat_name_ru = State()
    # Mahsulot
    adding_product_category = State()
    adding_product_name_uz = State()
    adding_product_name_ru = State()
    adding_product_desc_uz = State()
    adding_product_desc_ru = State()
    adding_product_price = State()
    adding_product_photo = State()
    # Stol
    adding_table_number = State()
    adding_table_capacity = State()
    # Sozlamalar
    setting_card = State()
    setting_owner = State()

# ========================
# /ADMIN BUYRUG'I
# ========================

@router.message(Command("admin"))
async def cmd_admin(message: Message, state: FSMContext):
    """Admin panelini ochish"""
    if not is_admin(message.from_user.id):
        await message.answer("❌ Ruxsat yo'q!")
        return

    await state.clear()
    await message.answer("👨‍💼 Admin panel:", reply_markup=admin_main_keyboard())

# ========================
# ADMIN ASOSIY MENYU
# ========================

@router.callback_query(F.data == "adm_main")
async def adm_main(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.clear()
    await callback.message.edit_text("👨‍💼 Admin panel:", reply_markup=admin_main_keyboard())
    await callback.answer()

# ========================
# MENYU BOSHQARUV
# ========================

@router.callback_query(F.data == "adm_menu")
async def adm_menu(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    await callback.message.edit_text("🍽️ Menyu boshqaruv:", reply_markup=admin_menu_keyboard())
    await callback.answer()

# --- Kategoriya qo'shish ---

@router.callback_query(F.data == "adm_add_cat")
async def adm_add_cat(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AdminStates.adding_cat_name_uz)
    await callback.message.edit_text("📝 Kategoriya nomini o'zbek tilida kiriting:")
    await callback.answer()

@router.message(AdminStates.adding_cat_name_uz)
async def adm_cat_name_uz(message: Message, state: FSMContext):
    await state.update_data(cat_name_uz=message.text.strip())
    await state.set_state(AdminStates.adding_cat_name_ru)
    await message.answer("📝 Kategoriya nomini rus tilida kiriting:")

@router.message(AdminStates.adding_cat_name_ru)
async def adm_cat_name_ru(message: Message, state: FSMContext):
    data = await state.get_data()
    name_uz = data.get("cat_name_uz")
    name_ru = message.text.strip()
    await add_category(name_uz, name_ru)
    await state.clear()
    await message.answer(f"✅ Kategoriya qo'shildi: {name_uz} / {name_ru}", reply_markup=admin_menu_keyboard())

# --- Kategoriya o'chirish ---

@router.callback_query(F.data == "adm_del_cat")
async def adm_del_cat(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    categories = await get_categories()
    if not categories:
        await callback.answer("Kategoriyalar yo'q", show_alert=True)
        return
    await callback.message.edit_text(
        "🗑️ O'chirish uchun kategoriyani tanlang:",
        reply_markup=admin_categories_keyboard(categories, "delcat")
    )
    await callback.answer()

@router.callback_query(F.data.startswith("delcat_"))
async def adm_confirm_del_cat(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    cat_id = int(callback.data.split("_")[1])
    await delete_category(cat_id)
    await callback.answer("✅ Kategoriya o'chirildi!", show_alert=True)
    await callback.message.edit_text("🍽️ Menyu boshqaruv:", reply_markup=admin_menu_keyboard())

# --- Kategoriyalar ro'yxati ---

@router.callback_query(F.data == "adm_list_cat")
async def adm_list_cat(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    categories = await get_categories()
    if not categories:
        await callback.answer("Kategoriyalar yo'q", show_alert=True)
        return
    text = "📋 Kategoriyalar:\n\n"
    for cat in categories:
        text += f"• {cat['name_uz']} / {cat['name_ru']}\n"
    await callback.message.edit_text(text, reply_markup=admin_back_keyboard("adm_menu"))
    await callback.answer()

# --- Mahsulot qo'shish ---

@router.callback_query(F.data == "adm_add_product")
async def adm_add_product(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    categories = await get_categories()
    if not categories:
        await callback.answer("Avval kategoriya qo'shing!", show_alert=True)
        return
    await state.set_state(AdminStates.adding_product_category)
    await callback.message.edit_text(
        "📂 Kategoriyani tanlang:",
        reply_markup=admin_categories_keyboard(categories, "pcat")
    )
    await callback.answer()

@router.callback_query(AdminStates.adding_product_category, F.data.startswith("pcat_"))
async def adm_product_cat(callback: CallbackQuery, state: FSMContext):
    cat_id = int(callback.data.split("_")[1])
    await state.update_data(product_category_id=cat_id)
    await state.set_state(AdminStates.adding_product_name_uz)
    await callback.message.edit_text("📝 Taom nomini o'zbek tilida kiriting:")
    await callback.answer()

@router.message(AdminStates.adding_product_name_uz)
async def adm_product_name_uz(message: Message, state: FSMContext):
    await state.update_data(product_name_uz=message.text.strip())
    await state.set_state(AdminStates.adding_product_name_ru)
    await message.answer("📝 Taom nomini rus tilida kiriting:")

@router.message(AdminStates.adding_product_name_ru)
async def adm_product_name_ru(message: Message, state: FSMContext):
    await state.update_data(product_name_ru=message.text.strip())
    await state.set_state(AdminStates.adding_product_desc_uz)
    await message.answer("📝 Tavsifni o'zbek tilida kiriting (yo'q bo'lsa '-' yozing):")

@router.message(AdminStates.adding_product_desc_uz)
async def adm_product_desc_uz(message: Message, state: FSMContext):
    desc = message.text.strip()
    if desc == "-":
        desc = ""
    await state.update_data(product_desc_uz=desc)
    await state.set_state(AdminStates.adding_product_desc_ru)
    await message.answer("📝 Tavsifni rus tilida kiriting (yo'q bo'lsa '-' yozing):")

@router.message(AdminStates.adding_product_desc_ru)
async def adm_product_desc_ru(message: Message, state: FSMContext):
    desc = message.text.strip()
    if desc == "-":
        desc = ""
    await state.update_data(product_desc_ru=desc)
    await state.set_state(AdminStates.adding_product_price)
    await message.answer("💰 Narxni so'mda kiriting (faqat raqam):")

@router.message(AdminStates.adding_product_price)
async def adm_product_price(message: Message, state: FSMContext):
    try:
        price = int(message.text.strip().replace(" ", "").replace(",", ""))
        if price <= 0:
            raise ValueError
    except ValueError:
        await message.answer("❌ To'g'ri narx kiriting!")
        return
    await state.update_data(product_price=price)
    await state.set_state(AdminStates.adding_product_photo)
    await message.answer("🖼️ Taom rasmini yuboring (yo'q bo'lsa '-' yozing):")

@router.message(AdminStates.adding_product_photo)
async def adm_product_photo(message: Message, state: FSMContext):
    if message.photo:
        photo_id = message.photo[-1].file_id
    else:
        photo_id = None

    data = await state.get_data()
    await add_product(
        category_id=data["product_category_id"],
        name_uz=data["product_name_uz"],
        name_ru=data["product_name_ru"],
        desc_uz=data["product_desc_uz"],
        desc_ru=data["product_desc_ru"],
        price=data["product_price"],
        photo_id=photo_id
    )
    await state.clear()
    await message.answer(
        f"✅ Taom qo'shildi: {data['product_name_uz']}",
        reply_markup=admin_menu_keyboard()
    )

# --- Mahsulot o'chirish ---

@router.callback_query(F.data == "adm_del_product")
async def adm_del_product(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    products = await get_all_products()
    if not products:
        await callback.answer("Taomlar yo'q", show_alert=True)
        return
    await callback.message.edit_text(
        "🗑️ O'chirish uchun taomni tanlang:",
        reply_markup=admin_products_keyboard(products, "delprod")
    )
    await callback.answer()

@router.callback_query(F.data.startswith("delprod_"))
async def adm_confirm_del_product(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    prod_id = int(callback.data.split("_")[1])
    await delete_product(prod_id)
    await callback.answer("✅ Taom o'chirildi!", show_alert=True)
    await callback.message.edit_text("🍽️ Menyu boshqaruv:", reply_markup=admin_menu_keyboard())

# --- Mavjudlikni o'zgartirish ---

@router.callback_query(F.data == "adm_toggle_product")
async def adm_toggle_product(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    products = await get_all_products()
    if not products:
        await callback.answer("Taomlar yo'q", show_alert=True)
        return
    await callback.message.edit_text(
        "🔄 Mavjudlikni o'zgartirish uchun taomni tanlang:",
        reply_markup=admin_products_keyboard(products, "toggleprod")
    )
    await callback.answer()

@router.callback_query(F.data.startswith("toggleprod_"))
async def adm_confirm_toggle(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    prod_id = int(callback.data.split("_")[1])
    await toggle_product_availability(prod_id)
    await callback.answer("✅ Mavjudlik o'zgartirildi!", show_alert=True)
    products = await get_all_products()
    await callback.message.edit_text(
        "🔄 Mavjudlikni o'zgartirish uchun taomni tanlang:",
        reply_markup=admin_products_keyboard(products, "toggleprod")
    )

# ========================
# STOLLAR BOSHQARUV
# ========================

@router.callback_query(F.data == "adm_tables")
async def adm_tables(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    await callback.message.edit_text("🪑 Stollar boshqaruv:", reply_markup=admin_tables_keyboard())
    await callback.answer()

@router.callback_query(F.data == "adm_add_table")
async def adm_add_table(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AdminStates.adding_table_number)
    await callback.message.edit_text("🔢 Stol raqamini kiriting:")
    await callback.answer()

@router.message(AdminStates.adding_table_number)
async def adm_table_number(message: Message, state: FSMContext):
    try:
        number = int(message.text.strip())
    except ValueError:
        await message.answer("❌ To'g'ri raqam kiriting!")
        return
    await state.update_data(table_number=number)
    await state.set_state(AdminStates.adding_table_capacity)
    await message.answer("👥 Stol sig'imini kiriting (necha kishi):")

@router.message(AdminStates.adding_table_capacity)
async def adm_table_capacity(message: Message, state: FSMContext):
    try:
        capacity = int(message.text.strip())
    except ValueError:
        await message.answer("❌ To'g'ri raqam kiriting!")
        return
    data = await state.get_data()
    await add_table(data["table_number"], capacity)
    await state.clear()
    await message.answer(
        f"✅ Stol #{data['table_number']} ({capacity} kishilik) qo'shildi!",
        reply_markup=admin_tables_keyboard()
    )

@router.callback_query(F.data == "adm_del_table")
async def adm_del_table_list(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    tables = await get_all_tables()
    if not tables:
        await callback.answer("Stollar yo'q", show_alert=True)
        return
    await callback.message.edit_text(
        "🗑️ O'chirish uchun stolni tanlang:",
        reply_markup=admin_tables_list_keyboard(tables, "deltable")
    )
    await callback.answer()

@router.callback_query(F.data.startswith("deltable_"))
async def adm_confirm_del_table(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    table_id = int(callback.data.split("_")[1])
    await delete_table(table_id)
    await callback.answer("✅ Stol o'chirildi!", show_alert=True)
    await callback.message.edit_text("🪑 Stollar boshqaruv:", reply_markup=admin_tables_keyboard())

@router.callback_query(F.data == "adm_list_tables")
async def adm_list_tables(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    tables = await get_all_tables()
    if not tables:
        await callback.answer("Stollar yo'q", show_alert=True)
        return
    text = "📋 Stollar ro'yxati:\n\n"
    for tbl in tables:
        status = "✅" if tbl["is_active"] else "❌"
        text += f"{status} Stol #{tbl['number']} - {tbl['capacity']} kishilik\n"
    await callback.message.edit_text(text, reply_markup=admin_back_keyboard("adm_tables"))
    await callback.answer()

# ========================
# BUYURTMALAR (ADMIN)
# ========================

@router.callback_query(F.data == "adm_orders")
async def adm_orders(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    orders = await get_pending_orders()
    if not orders:
        await callback.answer("Yangi buyurtmalar yo'q", show_alert=True)
        return

    from keyboards.admin_kb import order_confirm_keyboard
    for order in orders:
        items = await get_order_items(order["id"])
        lines = []
        for item in items:
            subtotal = item["price"] * item["quantity"]
            lines.append(f"  - {item['name_uz']} x{item['quantity']} = {subtotal:,} so'm")

        text = (
            f"📦 Buyurtma #{order['id']}\n"
            f"📞 Tel: {order['phone']}\n"
            f"🛒 Tarkib:\n" + "\n".join(lines) +
            f"\n💰 Jami: {order['total_amount']:,} so'm"
        )
        await callback.message.answer(text, reply_markup=order_confirm_keyboard(order["id"]))

    await callback.answer()

@router.callback_query(F.data.startswith("confirm_order_"))
async def confirm_order(callback: CallbackQuery, bot: Bot):
    if not is_admin(callback.from_user.id):
        return
    order_id = int(callback.data.split("_")[-1])
    order = await get_order(order_id)
    if not order:
        await callback.answer("Buyurtma topilmadi!", show_alert=True)
        return

    await update_order_status(order_id, "confirmed")

    # Foydalanuvchiga xabar
    user = await get_user(order["user_id"])
    if user:
        lang = user["language"]
        from config import t
        try:
            await bot.send_message(order["user_id"], t(lang, "order_confirmed"))
        except Exception:
            pass

    await callback.message.edit_caption(
        caption=callback.message.caption + "\n\n✅ TASDIQLANDI",
        reply_markup=None
    )
    await callback.answer("✅ Buyurtma tasdiqlandi!")

@router.callback_query(F.data.startswith("cancel_order_"))
async def cancel_order(callback: CallbackQuery, bot: Bot):
    if not is_admin(callback.from_user.id):
        return
    order_id = int(callback.data.split("_")[-1])
    order = await get_order(order_id)
    if not order:
        await callback.answer("Buyurtma topilmadi!", show_alert=True)
        return

    await update_order_status(order_id, "cancelled")

    user = await get_user(order["user_id"])
    if user:
        lang = user["language"]
        from config import t
        try:
            await bot.send_message(order["user_id"], t(lang, "order_cancelled"))
        except Exception:
            pass

    await callback.message.edit_caption(
        caption=callback.message.caption + "\n\n❌ BEKOR QILINDI",
        reply_markup=None
    )
    await callback.answer("❌ Buyurtma bekor qilindi!")

# ========================
# BRONLAR (ADMIN)
# ========================

@router.callback_query(F.data == "adm_reservations")
async def adm_reservations(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    reservations = await get_pending_reservations()
    if not reservations:
        await callback.answer("Yangi bronlar yo'q", show_alert=True)
        return

    from keyboards.admin_kb import reservation_confirm_keyboard
    for res in reservations:
        items = await get_reservation_items(res["id"])
        lines = []
        for item in items:
            subtotal = item["price"] * item["quantity"]
            lines.append(f"  - {item['name_uz']} x{item['quantity']} = {subtotal:,} so'm")

        food_part = "\n🍽️ Buyurtma:\n" + "\n".join(lines) if lines else ""
        pay_part = f"\n💳 To'lov: {res['payment_percent']}% = {res['payment_amount']:,} so'm" if res["payment_amount"] > 0 else ""

        text = (
            f"🗓️ Bron #{res['id']}\n"
            f"📞 Tel: {res['phone']}\n"
            f"🪑 Stol ID: {res['table_id']}\n"
            f"👥 Odam: {res['people_count']}\n"
            f"📅 Sana: {res['reservation_date']}\n"
            f"🕐 Vaqt: {res['reservation_time']}"
            f"{food_part}\n"
            f"💰 Jami: {res['total_amount']:,} so'm"
            f"{pay_part}"
        )

        if res["receipt_photo_id"]:
            await callback.message.answer_photo(
                photo=res["receipt_photo_id"],
                caption=text,
                reply_markup=reservation_confirm_keyboard(res["id"])
            )
        else:
            await callback.message.answer(text, reply_markup=reservation_confirm_keyboard(res["id"]))

    await callback.answer()

@router.callback_query(F.data.startswith("confirm_res_"))
async def confirm_reservation(callback: CallbackQuery, bot: Bot):
    if not is_admin(callback.from_user.id):
        return
    res_id = int(callback.data.split("_")[-1])
    res = await get_reservation(res_id)
    if not res:
        await callback.answer("Bron topilmadi!", show_alert=True)
        return

    await update_reservation_status(res_id, "confirmed")

    user = await get_user(res["user_id"])
    if user:
        lang = user["language"]
        from config import t
        try:
            await bot.send_message(res["user_id"], t(lang, "reservation_confirmed"))
        except Exception:
            pass

    try:
        await callback.message.edit_caption(
            caption=(callback.message.caption or "") + "\n\n✅ TASDIQLANDI",
            reply_markup=None
        )
    except Exception:
        await callback.message.edit_text(
            (callback.message.text or "") + "\n\n✅ TASDIQLANDI",
            reply_markup=None
        )
    await callback.answer("✅ Bron tasdiqlandi!")

@router.callback_query(F.data.startswith("cancel_res_"))
async def cancel_reservation(callback: CallbackQuery, bot: Bot):
    if not is_admin(callback.from_user.id):
        return
    res_id = int(callback.data.split("_")[-1])
    res = await get_reservation(res_id)
    if not res:
        await callback.answer("Bron topilmadi!", show_alert=True)
        return

    await update_reservation_status(res_id, "cancelled")

    user = await get_user(res["user_id"])
    if user:
        lang = user["language"]
        from config import t
        try:
            await bot.send_message(res["user_id"], t(lang, "reservation_cancelled"))
        except Exception:
            pass

    try:
        await callback.message.edit_caption(
            caption=(callback.message.caption or "") + "\n\n❌ BEKOR QILINDI",
            reply_markup=None
        )
    except Exception:
        await callback.message.edit_text(
            (callback.message.text or "") + "\n\n❌ BEKOR QILINDI",
            reply_markup=None
        )
    await callback.answer("❌ Bron bekor qilindi!")

# ========================
# SOZLAMALAR
# ========================

@router.callback_query(F.data == "adm_settings")
async def adm_settings(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    card = await get_setting("card_number")
    owner = await get_setting("card_owner")
    text = f"⚙️ Sozlamalar:\n\n💳 Karta: {card}\n👤 Egasi: {owner}"
    await callback.message.edit_text(text, reply_markup=admin_settings_keyboard())
    await callback.answer()

@router.callback_query(F.data == "adm_set_card")
async def adm_set_card(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AdminStates.setting_card)
    await callback.message.edit_text("💳 Yangi karta raqamini kiriting:")
    await callback.answer()

@router.message(AdminStates.setting_card)
async def adm_save_card(message: Message, state: FSMContext):
    await set_setting("card_number", message.text.strip())
    await state.clear()
    await message.answer("✅ Karta raqami yangilandi!", reply_markup=admin_settings_keyboard())

@router.callback_query(F.data == "adm_set_owner")
async def adm_set_owner(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AdminStates.setting_owner)
    await callback.message.edit_text("👤 Karta egasining ismini kiriting:")
    await callback.answer()

@router.message(AdminStates.setting_owner)
async def adm_save_owner(message: Message, state: FSMContext):
    await set_setting("card_owner", message.text.strip())
    await state.clear()
    await message.answer("✅ Karta egasi yangilandi!", reply_markup=admin_settings_keyboard())
