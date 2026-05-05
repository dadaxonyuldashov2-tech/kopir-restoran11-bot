from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# ========================
# ADMIN PANEL ASOSIY MENYU
# ========================

def admin_main_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🍽️ Menyu boshqaruv", callback_data="adm_menu")],
        [InlineKeyboardButton(text="🪑 Stollar boshqaruv", callback_data="adm_tables")],
        [InlineKeyboardButton(text="📦 Buyurtmalar", callback_data="adm_orders")],
        [InlineKeyboardButton(text="🗓️ Bronlar", callback_data="adm_reservations")],
        [InlineKeyboardButton(text="⚙️ Sozlamalar", callback_data="adm_settings")],
    ])

# ========================
# MENYU BOSHQARUV
# ========================

def admin_menu_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Kategoriya qo'shish", callback_data="adm_add_cat")],
        [InlineKeyboardButton(text="🗑️ Kategoriya o'chirish", callback_data="adm_del_cat")],
        [InlineKeyboardButton(text="📋 Kategoriyalar ro'yxati", callback_data="adm_list_cat")],
        [InlineKeyboardButton(text="➕ Taom qo'shish", callback_data="adm_add_product")],
        [InlineKeyboardButton(text="🗑️ Taom o'chirish", callback_data="adm_del_product")],
        [InlineKeyboardButton(text="🔄 Mavjudlik o'zgartirish", callback_data="adm_toggle_product")],
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data="adm_main")],
    ])

# ========================
# STOL BOSHQARUV
# ========================

def admin_tables_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Stol qo'shish", callback_data="adm_add_table")],
        [InlineKeyboardButton(text="🗑️ Stol o'chirish", callback_data="adm_del_table")],
        [InlineKeyboardButton(text="📋 Stollar ro'yxati", callback_data="adm_list_tables")],
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data="adm_main")],
    ])

# ========================
# SOZLAMALAR
# ========================

def admin_settings_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💳 Karta raqamini o'zgartirish", callback_data="adm_set_card")],
        [InlineKeyboardButton(text="👤 Karta egasini o'zgartirish", callback_data="adm_set_owner")],
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data="adm_main")],
    ])

# ========================
# BUYURTMA TASDIQLASH
# ========================

def order_confirm_keyboard(order_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"confirm_order_{order_id}"),
            InlineKeyboardButton(text="❌ Bekor qilish", callback_data=f"cancel_order_{order_id}"),
        ]
    ])

# ========================
# BRON TASDIQLASH
# ========================

def reservation_confirm_keyboard(res_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"confirm_res_{res_id}"),
            InlineKeyboardButton(text="❌ Bekor qilish", callback_data=f"cancel_res_{res_id}"),
        ]
    ])

# ========================
# KATEGORIYA TANLASH (mahsulot qo'shish uchun)
# ========================

def admin_categories_keyboard(categories, action: str) -> InlineKeyboardMarkup:
    buttons = []
    for cat in categories:
        buttons.append([InlineKeyboardButton(
            text=f"{cat['name_uz']} / {cat['name_ru']}",
            callback_data=f"{action}_{cat['id']}"
        )])
    buttons.append([InlineKeyboardButton(text="🔙 Orqaga", callback_data="adm_menu")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# ========================
# MAHSULOTLAR RO'YXATI (admin uchun)
# ========================

def admin_products_keyboard(products, action: str) -> InlineKeyboardMarkup:
    buttons = []
    for p in products:
        status = "✅" if p["is_available"] else "❌"
        buttons.append([InlineKeyboardButton(
            text=f"{status} {p['name_uz']} - {p['price']:,} so'm",
            callback_data=f"{action}_{p['id']}"
        )])
    buttons.append([InlineKeyboardButton(text="🔙 Orqaga", callback_data="adm_menu")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# ========================
# STOLLAR RO'YXATI (admin uchun)
# ========================

def admin_tables_list_keyboard(tables, action: str) -> InlineKeyboardMarkup:
    buttons = []
    for tbl in tables:
        buttons.append([InlineKeyboardButton(
            text=f"🪑 Stol #{tbl['number']} ({tbl['capacity']} kishilik)",
            callback_data=f"{action}_{tbl['id']}"
        )])
    buttons.append([InlineKeyboardButton(text="🔙 Orqaga", callback_data="adm_tables")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# ========================
# ORQAGA TUGMASI
# ========================

def admin_back_keyboard(cb: str = "adm_main") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data=cb)]
    ])
