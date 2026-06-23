"""依赖注入。"""
from typing import AsyncIterator

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session


async def get_db() -> AsyncIterator[AsyncSession]:
    async for s in get_session():
        yield s
