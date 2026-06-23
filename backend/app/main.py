"""FastAPI 应用入口。"""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import api_router
from app.core.config import settings

logging.basicConfig(
    level=logging.DEBUG if settings.app_debug else logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("novel")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """启动时建表。"""
    from app.core.database import engine
    from app.models import Base  # noqa: F401  确保所有模型已导入

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("数据库表已就绪")
    yield
    await engine.dispose()


app = FastAPI(
    title="AI 小说创作系统",
    description="状态驱动 + 知识驱动 + 工作流驱动的 AI 长篇小说创作系统（MVP）",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/")
async def root():
    return {
        "name": "AI 小说创作系统",
        "version": "0.1.0",
        "docs": "/docs",
        "llm_configured": settings.has_llm_key(),
    }
