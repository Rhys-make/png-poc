# init_db.py
import asyncio
from db_async import get_pool

async def users_table():
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL,
            password VARCHAR(100) NOT NULL,
            role VARCHAR(20) DEFAULT 'user'
        );
        """)
        
        # 为现有用户添加role字段（如果不存在）
        try:
            await conn.execute("""
            ALTER TABLE users ADD COLUMN IF NOT EXISTS role VARCHAR(20) DEFAULT 'user';
            """)
        except:
            pass  # 如果字段已存在，忽略错误


async def documents_table():
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id SERIAL PRIMARY KEY,
                filename VARCHAR(255) NOT NULL,
                file_path VARCHAR(500) NOT NULL,
                classification VARCHAR(100),
                username VARCHAR(100),
                access VARCHAR(50),
                upload_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                dify_doc_id VARCHAR(255),
                stagename VARCHAR(100) DEFAULT 'draft_proposal',
                status INTEGER DEFAULT 0
            )
        """)


async def comments_table():
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute("""
        CREATE TABLE IF NOT EXISTS comments (
            id SERIAL PRIMARY KEY,
            document_id INTEGER,
            username VARCHAR(50),
            comment TEXT,
            suggestion TEXT,
            created_date DATE
        );
        """)



# login_logs_table已删除 - JWT系统不再需要此表

async def history_table():
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute("""
        CREATE TABLE IF NOT EXISTS history (
        id SERIAL PRIMARY KEY,
        document_id INTEGER NOT NULL,
        filename VARCHAR(255) NOT NULL,
        classification VARCHAR(255),
        access VARCHAR(50),
        upload_time TIMESTAMP,
        username VARCHAR(255),
        file_path VARCHAR(512) NOT NULL
        );
        """)

async def init_all_tables():
    """异步初始化所有数据库表"""
    await users_table()
    await documents_table()
    await comments_table()
    await history_table()
    print("所有数据库表初始化完成")

if __name__ == "__main__":
    asyncio.run(init_all_tables())
