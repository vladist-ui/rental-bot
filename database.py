# Работа с SQLite через aiosqlite
import aiosqlite

DB_PATH = "bot.db"


async def init_db():
    # Создаём таблицы при первом запуске
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                language TEXT DEFAULT 'ru',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                name TEXT,
                contact TEXT,
                budget_min INTEGER,
                budget_max INTEGER,
                district TEXT,
                term_from TEXT,
                rooms TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.commit()


async def set_language(user_id: int, lang: str):
    # Сохраняем/обновляем язык пользователя
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT INTO users (user_id, language) VALUES (?, ?)
               ON CONFLICT(user_id) DO UPDATE SET language = excluded.language""",
            (user_id, lang),
        )
        await db.commit()


async def get_language(user_id: int) -> str:
    # Язык пользователя, по умолчанию ru
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT language FROM users WHERE user_id = ?", (user_id,)
        ) as cur:
            row = await cur.fetchone()
            return row[0] if row else "ru"


async def add_lead(user_id: int, name: str, contact: str, budget_min: int,
                   budget_max: int, district: str, term_from: str, rooms: str) -> int:
    # Сохраняем заявку, возвращаем её id
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            """INSERT INTO leads (user_id, name, contact, budget_min, budget_max,
                                  district, term_from, rooms)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (user_id, name, contact, budget_min, budget_max, district, term_from, rooms),
        )
        await db.commit()
        return cur.lastrowid


async def get_last_leads(limit: int = 10) -> list:
    # Последние заявки для админа
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM leads ORDER BY id DESC LIMIT ?", (limit,)
        ) as cur:
            return await cur.fetchall()
