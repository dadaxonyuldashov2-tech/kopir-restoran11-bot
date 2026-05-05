from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from config import t

# ========================
# TIL TANLASH KLAVIATURASI
# ========================

def lang_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🇺🇿 O'zbek", callback_data="lang_uz"),
            InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang_ru"),
        ]
    ])

# ========================
# ASOSIY MENYU KLAVIATURASI
# ========================

def main_menu_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t(lang, "menu_btn"), callback_data="open_menu")],
        [InlineKeyboardButton(text=t(lang, "delivery_btn"), callback_data="open_delivery")],
        [InlineKeyboardButton(text=t(lang, "reservation_btn"), callback_data="open_reservation")],
        [InlineKeyboardButton(text=t(lang, "my_orders_btn"), callback_data="my_orders")],
    ])

# ========================
# KATEGORIYA KLAVIATURASI
# ========================

def categories_keyboard(categories, lang: str, back_cb: str = "main_menu") -> InlineKeyboardMarkup:
    buttons = []
    for cat in categories:
        name = cat["name_uz"] if lang == "uz" else cat["name_ru"]
        buttons.append([InlineKeyboardButton(text=name, callback_data=f"cat_{cat['id']}")])
    buttons.append([InlineKeyboardButton(text=t(lang, "back"), callback_data=back_cb)])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# ========================
# MAHSULOTLAR KLAVIATURASI
# ========================

def products_keyboard(products, lang: str, category_id: int) -> InlineKeyboardMarkup:
    buttons = []
    for p in products:
        name = p["name_uz"] if lang == "uz" else p["name_ru"]
        price = f"{p['price']:,} so'm"
        buttons.append([InlineKeyboardButton(
            text=f"{name} - {price}",
            callback_data=f"product_{p['id']}"
        )])
    buttons.append([InlineKeyboardButton(text=t(lang, "back"), callback_data=f"delivery_cat_back")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# ========================
# MAHSULOT DETAIL KLAVIATURASI
# ========================

def product_detail_keyboard(lang: str, product_id: int, category_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t(lang, "add_to_cart"), callback_data=f"addcart_{product_id}")],
        [InlineKeyboardButton(text=t(lang, "back"), callback_data=f"cat_{category_id}")],
    ])

# ========================
# SAVAT KLAVIATURASI
# ========================

def cart_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t(lang, "add_more"), callback_data="open_delivery")],
        [InlineKeyboardButton(text=t(lang, "order_btn"), callback_data="checkout")],
        [InlineKeyboardButton(text=t(lang, "back"), callback_data="main_menu")],
    ])

# ========================
# TELEFON YUBORISH KLAVIATURASI
# ========================

def phone_keyboard(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=t(lang, "send_phone_btn"), request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True
    )

# ========================
# JOYLASHUV YUBORISH KLAVIATURASI
# ========================

def location_keyboard(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=t(lang, "send_location_btn"), request_location=True)]],
        resize_keyboard=True,
        one_time_keyboard=True
    )

# ========================
# STOLLAR KLAVIATURASI
# ========================

def tables_keyboard(tables, lang: str) -> InlineKeyboardMarkup:
    buttons = []
    for tbl in tables:
        text = t(lang, "table_info", num=tbl["number"], capacity=tbl["capacity"])
        buttons.append([InlineKeyboardButton(text=text, callback_data=f"table_{tbl['id']}")])
    buttons.append([InlineKeyboardButton(text=t(lang, "back"), callback_data="main_menu")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# ========================
# SANA TANLASH KLAVIATURASI (30 kun)
# ========================

def dates_keyboard(lang: str) -> InlineKeyboardMarkup:
    from datetime import date, timedelta
    buttons = []
    row = []
    today = date.today()
    for i in range(30):
        d = today + timedelta(days=i)
        label = d.strftime("%d.%m")
        cb = f"resdate_{d.strftime('%Y-%m-%d')}"
        row.append(InlineKeyboardButton(text=label, callback_data=cb))
        if len(row) == 4:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([InlineKeyboardButton(text=t(lang, "back"), callback_data="open_reservation")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# ========================
# VAQT TANLASH KLAVIATURASI (har 30 daqiqada)
# ========================

def times_keyboard(lang: str) -> InlineKeyboardMarkup:
    buttons = []
    row = []
    for hour in range(10, 23):
        for minute in [0, 30]:
            time_str = f"{hour:02d}:{minute:02d}"
            row.append(InlineKeyboardButton(text=time_str, callback_data=f"restime_{time_str}"))
            if len(row) == 4:
                buttons.append(row)
                row = []
    if row:
        buttons.append(row)
    buttons.append([InlineKeyboardButton(text=t(lang, "back"), callback_data="res_choose_date")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# ========================
# HA/YO'Q KLAVIATURASI
# ========================

def yes_no_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text=t(lang, "yes"), callback_data="res_food_yes"),
            InlineKeyboardButton(text=t(lang, "no"), callback_data="res_food_no"),
        ]
    ])

# ========================
# TO'LOV FOIZI TANLASH
# ========================

def payment_percent_keyboard(lang: str, total: int) -> InlineKeyboardMarkup:
    half = total // 2
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text=t(lang, "pay_50", amount=f"{half:,}"),
            callback_data="respay_50"
        )],
        [InlineKeyboardButton(
            text=t(lang, "pay_100", amount=f"{total:,}"),
            callback_data="respay_100"
        )],
    ])

# ========================
# ORQAGA TUGMASI
# ========================

def back_keyboard(lang: str, cb: str = "main_menu") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t(lang, "back"), callback_data=cb)]
    ])
