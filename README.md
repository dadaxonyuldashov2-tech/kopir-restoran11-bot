# 🍽️ Ko'pir Restoran Bot

Python + Aiogram 3 da yozilgan to'liq Telegram restoran boti.

## 📁 Fayl Strukturasi

```
kopir_restoran_bot/
├── bot.py              # Asosiy fayl
├── config.py           # Sozlamalar va matnlar
├── database.py         # Barcha DB funksiyalari
├── handlers/
│   ├── admin.py        # Admin panel
│   ├── common.py       # /start, til tanlash, asosiy menyu
│   ├── delivery.py     # Yetkazib berish oqimi
│   └── reservation.py  # Stol bron qilish oqimi
├── keyboards/
│   ├── admin_kb.py     # Admin klaviaturaları
│   └── user_kb.py      # Foydalanuvchi klaviaturaları
├── middlewares/
│   └── language.py     # Til middleware
├── .env                # Token va admin ID
├── requirements.txt
└── README.md
```

## ⚙️ O'rnatish

### 1. Kutubxonalarni o'rnatish

```bash
pip install -r requirements.txt
```

### 2. .env faylini sozlash

```env
BOT_TOKEN=your_bot_token_here
ADMIN_ID=your_telegram_id_here
```

**Bot tokenini olish:** [@BotFather](https://t.me/BotFather) → /newbot

**Admin ID ni olish:** [@userinfobot](https://t.me/userinfobot) yoki [@getmyid_bot](https://t.me/getmyid_bot)

### 3. Botni ishga tushirish

```bash
python bot.py
```

---

## 🤖 Bot Imkoniyatlari

### Foydalanuvchi uchun:
- 🌐 O'zbek / Rus tili tanlash
- 🍽️ Menyu ko'rish (kategoriyalar va taomlar)
- 🛵 Yetkazib berish buyurtmasi
- 🪑 Stol bron qilish (taom buyurtma bilan yoki yo'q)
- 📦 Buyurtmalar tarixi

### Admin uchun (`/admin`):
- ➕ Kategoriya va taom qo'shish/o'chirish
- 🔄 Taom mavjudligini boshqarish
- 🪑 Stol qo'shish/o'chirish
- 📦 Yangi buyurtmalarni ko'rish va tasdiqlash
- 🗓️ Bronlarni ko'rish va tasdiqlash
- ⚙️ Karta raqam va egasini o'zgartirish

---

## 📝 Muhim Texnik Ma'lumotlar

- **Aiogram:** 3.4.1 (async)
- **Database:** SQLite + aiosqlite (async)
- **FSM:** MemoryStorage (qayta ishga tushirilganda tozalanadi)
- **Til:** Middleware orqali har bir so'rovda yuklanadi

## 🛠️ Kengaytirish

### Webhook qo'shish (server uchun)
`bot.py` dagi `dp.start_polling(bot)` ni webhook ga almashtiring.

### Persistant FSM saqlash
`MemoryStorage` o'rniga `RedisStorage` ishlating.
