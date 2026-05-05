import os
from dotenv import load_dotenv

# .env fayldan o'zgaruvchilarni yuklash
load_dotenv()

# Bot token va admin ID
BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

# Database fayli nomi
DB_NAME = "kopir_restoran.db"

# Ikki tildagi matnlar
TEXTS = {
    "uz": {
        "choose_lang": "🌐 Tilni tanlang / Выберите язык:",
        "lang_selected": "✅ O'zbek tili tanlandi!",
        "main_menu": "🏠 Asosiy menyu:",
        "menu_btn": "🍽️ Menyu",
        "delivery_btn": "🛵 Yetkazib berish",
        "reservation_btn": "🪑 Stol bron qilish",
        "my_orders_btn": "📦 Mening buyurtmalarim",
        "categories": "📂 Kategoriyani tanlang:",
        "products": "🍽️ Taomni tanlang:",
        "add_to_cart": "🛒 Savatga qo'shish",
        "cart": "🛒 Savat:",
        "cart_empty": "🛒 Savat bo'sh",
        "total": "💰 Jami:",
        "add_more": "➕ Taom qo'shish",
        "order_btn": "✅ Buyurtma berish",
        "send_phone": "📞 Telefon raqamingizni yuboring:",
        "send_location": "📍 Joylashuvingizni yuboring:",
        "send_location_btn": "📍 Joylashuvni yuborish",
        "send_phone_btn": "📞 Telefon yuborish",
        "payment_info": "💳 To'lov uchun:\n{card} ({owner})\n\nChekni yuboring:",
        "send_receipt": "🧾 To'lov chekini yuboring (rasm):",
        "order_received": "✅ Buyurtmangiz qabul qilindi! Admin tasdiqlashini kuting.",
        "order_confirmed": "✅ Buyurtmangiz tasdiqlandi! Tez orada yetkazib beriladi.",
        "order_cancelled": "❌ Buyurtmangiz bekor qilindi. Savollar uchun bog'laning.",
        "back": "🔙 Orqaga",
        "cancel": "❌ Bekor qilish",
        "enter_people_count": "👥 Nechta odam bo'lasiz? (raqam kiriting):",
        "choose_date": "📅 Sanani tanlang:",
        "choose_time": "🕐 Vaqtni tanlang:",
        "order_food_question": "🍽️ Taom ham buyurtma qilmoqchimisiz?",
        "yes": "✅ Ha",
        "no": "❌ Yo'q",
        "choose_payment": "💳 To'lov miqdorini tanlang:",
        "pay_50": "50% to'lash = {amount} so'm",
        "pay_100": "100% to'lash = {amount} so'm",
        "reservation_received": "✅ Broningiz qabul qilindi! Admin tasdiqlashini kuting.",
        "reservation_confirmed": "✅ Broningiz tasdiqlandi! Kutib qolamiz.",
        "reservation_cancelled": "❌ Broningiz bekor qilindi.",
        "no_tables": "😔 Hozircha bo'sh stol yo'q.",
        "choose_table": "🪑 Stolni tanlang:",
        "table_info": "🪑 Stol #{num} ({capacity} kishilik)",
        "no_orders": "📦 Hozircha buyurtmalaringiz yo'q.",
        "order_status_pending": "⏳ Kutilmoqda",
        "order_status_confirmed": "✅ Tasdiqlangan",
        "order_status_cancelled": "❌ Bekor qilingan",
        "invalid_number": "❌ Iltimos, to'g'ri raqam kiriting.",
        "people_count_error": "❌ Odam soni stol sig'imidan oshmasligi kerak.",
    },
    "ru": {
        "choose_lang": "🌐 Tilni tanlang / Выберите язык:",
        "lang_selected": "✅ Выбран русский язык!",
        "main_menu": "🏠 Главное меню:",
        "menu_btn": "🍽️ Меню",
        "delivery_btn": "🛵 Доставка",
        "reservation_btn": "🪑 Бронирование стола",
        "my_orders_btn": "📦 Мои заказы",
        "categories": "📂 Выберите категорию:",
        "products": "🍽️ Выберите блюдо:",
        "add_to_cart": "🛒 В корзину",
        "cart": "🛒 Корзина:",
        "cart_empty": "🛒 Корзина пуста",
        "total": "💰 Итого:",
        "add_more": "➕ Добавить блюдо",
        "order_btn": "✅ Оформить заказ",
        "send_phone": "📞 Отправьте ваш номер телефона:",
        "send_location": "📍 Отправьте вашу геолокацию:",
        "send_location_btn": "📍 Отправить геолокацию",
        "send_phone_btn": "📞 Отправить телефон",
        "payment_info": "💳 Для оплаты:\n{card} ({owner})\n\nОтправьте чек:",
        "send_receipt": "🧾 Отправьте чек об оплате (фото):",
        "order_received": "✅ Ваш заказ принят! Ожидайте подтверждения администратора.",
        "order_confirmed": "✅ Ваш заказ подтверждён! Скоро доставим.",
        "order_cancelled": "❌ Ваш заказ отменён. Свяжитесь с нами по вопросам.",
        "back": "🔙 Назад",
        "cancel": "❌ Отмена",
        "enter_people_count": "👥 Сколько человек будет? (введите число):",
        "choose_date": "📅 Выберите дату:",
        "choose_time": "🕐 Выберите время:",
        "order_food_question": "🍽️ Хотите также заказать еду?",
        "yes": "✅ Да",
        "no": "❌ Нет",
        "choose_payment": "💳 Выберите сумму оплаты:",
        "pay_50": "50% оплатить = {amount} сум",
        "pay_100": "100% оплатить = {amount} сум",
        "reservation_received": "✅ Ваше бронирование принято! Ожидайте подтверждения.",
        "reservation_confirmed": "✅ Ваше бронирование подтверждено! Ждём вас.",
        "reservation_cancelled": "❌ Ваше бронирование отменено.",
        "no_tables": "😔 Свободных столов пока нет.",
        "choose_table": "🪑 Выберите стол:",
        "table_info": "🪑 Стол #{num} (на {capacity} человек)",
        "no_orders": "📦 У вас пока нет заказов.",
        "order_status_pending": "⏳ Ожидает",
        "order_status_confirmed": "✅ Подтверждён",
        "order_status_cancelled": "❌ Отменён",
        "invalid_number": "❌ Пожалуйста, введите корректное число.",
        "people_count_error": "❌ Количество людей не должно превышать вместимость стола.",
    }
}

def t(lang: str, key: str, **kwargs) -> str:
    """Tilga qarab matn qaytaradi"""
    text = TEXTS.get(lang, TEXTS["uz"]).get(key, key)
    if kwargs:
        text = text.format(**kwargs)
    return text
