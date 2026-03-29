"""
Database connection pool — context manager pattern, no class state.
"""
import os
import asyncpg


async def create_pool() -> asyncpg.Pool:
    return await asyncpg.create_pool(dsn=os.environ["DATABASE_URL"], min_size=2, max_size=10)


async def run_migrations(pool: asyncpg.Pool, migration_path: str = "migrations/001_init.sql") -> None:
    sql = open(migration_path).read()
    async with pool.acquire() as conn:
        await conn.execute(sql)
