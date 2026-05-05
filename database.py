import aiosqlite
from config import DB_NAME

# ========================
# DATABASE YARATISH
# ========================

async def create_tables():
    """Barcha jadvallarni yaratish"""
    async with aiosqlite.connect(DB_NAME) as db:
        # Foydalanuvchilar jadvali
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                telegram_id INTEGER UNIQUE NOT NULL,
                username TEXT,
                full_name TEXT,
                phone TEXT,
                language TEXT DEFAULT 'uz',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Kategoriyalar jadvali
        await db.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name_uz TEXT NOT NULL,
                name_ru TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Mahsulotlar (taomlar) jadvali
        await db.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_id INTEGER NOT NULL,
                name_uz TEXT NOT NULL,
                name_ru TEXT NOT NULL,
                description_uz TEXT,
                description_ru TEXT,
                price INTEGER NOT NULL,
                photo_id TEXT,
                is_available INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (category_id) REFERENCES categories(id)
            )
        """)

        # Buyurtmalar jadvali
        await db.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                phone TEXT,
                latitude REAL,
                longitude REAL,
                total_amount INTEGER DEFAULT 0,
                status TEXT DEFAULT 'pending',
                receipt_photo_id TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(telegram_id)
            )
        """)

        # Buyurtma tarkibi jadvali
        await db.execute("""
            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER DEFAULT 1,
                price INTEGER NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders(id),
                FOREIGN KEY (product_id) REFERENCES products(id)
            )
        """)

        # Stollar jadvali
        await db.execute("""
            CREATE TABLE IF NOT EXISTS tables (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                number INTEGER UNIQUE NOT NULL,
                capacity INTEGER NOT NULL,
                is_active INTEGER DEFAULT 1
            )
        """)

        # Bronlar jadvali
        await db.execute("""
            CREATE TABLE IF NOT EXISTS reservations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                table_id INTEGER NOT NULL,
                phone TEXT,
                people_count INTEGER NOT NULL,
                reservation_date TEXT NOT NULL,
                reservation_time TEXT NOT NULL,
                total_amount INTEGER DEFAULT 0,
                payment_percent INTEGER DEFAULT 0,
                payment_amount INTEGER DEFAULT 0,
                status TEXT DEFAULT 'pending',
                receipt_photo_id TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(telegram_id),
                FOREIGN KEY (table_id) REFERENCES tables(id)
            )
        """)

        # Bron tarkibi (buyurtma qilingan taomlar)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS reservation_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                reservation_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER DEFAULT 1,
                price INTEGER NOT NULL,
                FOREIGN KEY (reservation_id) REFERENCES reservations(id),
                FOREIGN KEY (product_id) REFERENCES products(id)
            )
        """)

        # Sozlamalar jadvali
        await db.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        """)

        # Default sozlamalar
        await db.execute("""
            INSERT OR IGNORE INTO settings (key, value) VALUES
            ('card_number', '8600 0000 0000 0000'),
            ('card_owner', 'Ko\'pir Restoran')
        """)

        await db.commit()

# ========================
# FOYDALANUVCHI FUNKSIYALARI
# ========================

async def get_user(telegram_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM users WHERE telegram_id = ?", (telegram_id,))
        return await cursor.fetchone()

async def create_or_update_user(telegram_id: int, username: str, full_name: str):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            INSERT INTO users (telegram_id, username, full_name)
            VALUES (?, ?, ?)
            ON CONFLICT(telegram_id) DO UPDATE SET username=?, full_name=?
        """, (telegram_id, username, full_name, username, full_name))
        await db.commit()

async def set_user_language(telegram_id: int, language: str):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("UPDATE users SET language = ? WHERE telegram_id = ?", (language, telegram_id))
        await db.commit()

async def set_user_phone(telegram_id: int, phone: str):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("UPDATE users SET phone = ? WHERE telegram_id = ?", (phone, telegram_id))
        await db.commit()

async def get_user_language(telegram_id: int) -> str:
    user = await get_user(telegram_id)
    if user:
        return user["language"]
    return "uz"

# ========================
# KATEGORIYA FUNKSIYALARI
# ========================

async def get_categories():
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM categories ORDER BY id")
        return await cursor.fetchall()

async def add_category(name_uz: str, name_ru: str):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("INSERT INTO categories (name_uz, name_ru) VALUES (?, ?)", (name_uz, name_ru))
        await db.commit()

async def delete_category(category_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("DELETE FROM products WHERE category_id = ?", (category_id,))
        await db.execute("DELETE FROM categories WHERE id = ?", (category_id,))
        await db.commit()

# ========================
# MAHSULOT FUNKSIYALARI
# ========================

async def get_products_by_category(category_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM products WHERE category_id = ? AND is_available = 1 ORDER BY id",
            (category_id,)
        )
        return await cursor.fetchall()

async def get_all_products():
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT p.*, c.name_uz as cat_name_uz FROM products p JOIN categories c ON p.category_id = c.id ORDER BY p.id")
        return await cursor.fetchall()

async def get_product(product_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM products WHERE id = ?", (product_id,))
        return await cursor.fetchone()

async def add_product(category_id, name_uz, name_ru, desc_uz, desc_ru, price, photo_id):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            INSERT INTO products (category_id, name_uz, name_ru, description_uz, description_ru, price, photo_id)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (category_id, name_uz, name_ru, desc_uz, desc_ru, price, photo_id))
        await db.commit()

async def delete_product(product_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("DELETE FROM products WHERE id = ?", (product_id,))
        await db.commit()

async def toggle_product_availability(product_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "UPDATE products SET is_available = CASE WHEN is_available = 1 THEN 0 ELSE 1 END WHERE id = ?",
            (product_id,)
        )
        await db.commit()

# ========================
# STOL FUNKSIYALARI
# ========================

async def get_tables():
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM tables WHERE is_active = 1 ORDER BY number")
        return await cursor.fetchall()

async def get_all_tables():
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM tables ORDER BY number")
        return await cursor.fetchall()

async def get_table(table_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM tables WHERE id = ?", (table_id,))
        return await cursor.fetchone()

async def add_table(number: int, capacity: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("INSERT INTO tables (number, capacity) VALUES (?, ?)", (number, capacity))
        await db.commit()

async def delete_table(table_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("UPDATE tables SET is_active = 0 WHERE id = ?", (table_id,))
        await db.commit()

# ========================
# BUYURTMA FUNKSIYALARI
# ========================

async def create_order(user_id, phone, latitude, longitude, total_amount, receipt_photo_id, items):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute("""
            INSERT INTO orders (user_id, phone, latitude, longitude, total_amount, receipt_photo_id)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, phone, latitude, longitude, total_amount, receipt_photo_id))
        order_id = cursor.lastrowid
        for item in items:
            await db.execute("""
                INSERT INTO order_items (order_id, product_id, quantity, price)
                VALUES (?, ?, ?, ?)
            """, (order_id, item["product_id"], item["quantity"], item["price"]))
        await db.commit()
        return order_id

async def get_order(order_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM orders WHERE id = ?", (order_id,))
        return await cursor.fetchone()

async def get_order_items(order_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("""
            SELECT oi.*, p.name_uz, p.name_ru FROM order_items oi
            JOIN products p ON oi.product_id = p.id
            WHERE oi.order_id = ?
        """, (order_id,))
        return await cursor.fetchall()

async def update_order_status(order_id: int, status: str):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("UPDATE orders SET status = ? WHERE id = ?", (status, order_id))
        await db.commit()

async def get_user_orders(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM orders WHERE user_id = ? ORDER BY created_at DESC LIMIT 10",
            (user_id,)
        )
        return await cursor.fetchall()

async def get_pending_orders():
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM orders WHERE status = 'pending' ORDER BY created_at DESC")
        return await cursor.fetchall()

# ========================
# BRON FUNKSIYALARI
# ========================

async def create_reservation(user_id, table_id, phone, people_count, date, time,
                              total_amount, payment_percent, payment_amount, receipt_photo_id, items):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute("""
            INSERT INTO reservations
            (user_id, table_id, phone, people_count, reservation_date, reservation_time,
             total_amount, payment_percent, payment_amount, receipt_photo_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (user_id, table_id, phone, people_count, date, time,
              total_amount, payment_percent, payment_amount, receipt_photo_id))
        res_id = cursor.lastrowid
        for item in items:
            await db.execute("""
                INSERT INTO reservation_items (reservation_id, product_id, quantity, price)
                VALUES (?, ?, ?, ?)
            """, (res_id, item["product_id"], item["quantity"], item["price"]))
        await db.commit()
        return res_id

async def get_reservation(res_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("""
            SELECT r.*, t.number as table_number, t.capacity as table_capacity
            FROM reservations r JOIN tables t ON r.table_id = t.id
            WHERE r.id = ?
        """, (res_id,))
        return await cursor.fetchone()

async def get_reservation_items(res_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("""
            SELECT ri.*, p.name_uz, p.name_ru FROM reservation_items ri
            JOIN products p ON ri.product_id = p.id
            WHERE ri.reservation_id = ?
        """, (res_id,))
        return await cursor.fetchall()

async def update_reservation_status(res_id: int, status: str):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("UPDATE reservations SET status = ? WHERE id = ?", (status, res_id))
        await db.commit()

async def get_pending_reservations():
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM reservations WHERE status = 'pending' ORDER BY created_at DESC")
        return await cursor.fetchall()

async def get_user_reservations(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM reservations WHERE user_id = ? ORDER BY created_at DESC LIMIT 10",
            (user_id,)
        )
        return await cursor.fetchall()

# ========================
# SOZLAMALAR FUNKSIYALARI
# ========================

async def get_setting(key: str) -> str:
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute("SELECT value FROM settings WHERE key = ?", (key,))
        row = await cursor.fetchone()
        return row[0] if row else ""

async def set_setting(key: str, value: str):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, value))
        await db.commit()
