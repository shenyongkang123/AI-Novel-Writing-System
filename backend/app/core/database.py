"""数据库引擎与会话工厂。SQLite + WAL 模式。"""
from __future__ import annotations

import asyncio
import os
from contextlib import asynccontextmanager
from typing import AsyncIterator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import settings

# 确保 data 目录存在（SQLite 文件路径）
_db_path = settings.database_url.split("///")[-1]
_db_dir = os.path.dirname(_db_path)
if _db_dir and not os.path.isabs(_db_dir):
    _db_dir = os.path.abspath(_db_dir)
if _db_dir:
    os.makedirs(_db_dir, exist_ok=True)

engine = create_async_engine(
    settings.database_url,
    echo=False,
    future=True,
    # SQLite 需在连接上开 WAL
    connect_args={"check_same_thread": False},
)

# 写串行化锁：SQLite 单写，避免并发写冲突
_write_lock = asyncio.Lock()

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


@asynccontextmanager
async def get_write_session() -> AsyncIterator[AsyncSession]:
    """写会话：串行化，保证 SQLite 写安全。"""
    async with _write_lock:
        async with AsyncSessionLocal() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise


async def get_session() -> AsyncIterator[AsyncSession]:
    """读会话（FastAPI 依赖注入用）。"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def _set_sqlite_pragma(dbapi_conn, _record):
    """开启 WAL 与外键约束。"""
    cur = dbapi_conn.cursor()
    cur.execute("PRAGMA journal_mode=WAL")
    cur.execute("PRAGMA foreign_keys=ON")
    cur.execute("PRAGMA synchronous=NORMAL")
    cur.close()


from sqlalchemy import event  # noqa: E402

# 对同步 DBAPI 连接设置 pragma（aiosqlite 透过 sync_driver 触发）
sync_engine = engine.sync_engine
event.listen(sync_engine, "connect", _set_sqlite_pragma)
