import aiosqlite
from config import DB_PATH

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""CREATE TABLE IF NOT EXISTS messages(
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
            role TEXT NOT NULL, content TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
        await db.execute("""CREATE TABLE IF NOT EXISTS limits(
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
            notice TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
        await db.commit()

async def add_message(user_id, role, content):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT INTO messages(user_id,role,content) VALUES(?,?,?)",
                         (user_id, role, content))
        await db.commit()

async def history(user_id, count=12):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "SELECT role,content FROM messages WHERE user_id=? ORDER BY id DESC LIMIT ?",
            (user_id, count))
        rows = await cur.fetchall()
    return [{"role": r, "content": c} for r, c in reversed(rows)]

async def clear_history(user_id):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM messages WHERE user_id=?", (user_id,))
        await db.commit()

async def set_limit_notice(user_id, notice):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT INTO limits(user_id,notice) VALUES(?,?)", (user_id, notice))
        await db.commit()

async def get_limit_notice(user_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "SELECT notice,created_at FROM limits WHERE user_id=? ORDER BY id DESC LIMIT 1",
            (user_id,))
        return await cur.fetchone()
