"""模型路由网关：按 task_type 解析配置并调用 LLM。"""
from __future__ import annotations

import logging
from typing import AsyncIterator, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.provider import LLMProvider, ModelCfg, provider
from app.models import ModelConfig
from app.core.database import AsyncSessionLocal

logger = logging.getLogger("novel.ai.gateway")


class ModelGateway:
    """按 task_type 路由到不同 provider/model。"""

    def __init__(self, llm: LLMProvider) -> None:
        self.llm = llm

    async def _load_db_override(self, task_type: str) -> Optional[ModelCfg]:
        """从 DB 读取该 task_type 的覆盖配置。"""
        async with AsyncSessionLocal() as db:
            result = await db.execute(
                select(ModelConfig).where(
                    ModelConfig.task_type == task_type, ModelConfig.enabled == True  # noqa: E712
                )
            )
            cfg = result.scalars().first()
            if not cfg or not cfg.model_name:
                return None
            return ModelCfg(
                task_type=task_type,
                model=cfg.model_name,
                api_base=cfg.api_base or "",
                api_key="",  # 仍用 .env 默认 key
                temperature=cfg.temperature,
                max_tokens=cfg.max_tokens,
            )

    async def resolve(self, task_type: str) -> ModelCfg:
        db_override = await self._load_db_override(task_type)
        # DB 的 api_base 若为空，回退 .env
        if db_override and not db_override.api_base:
            from app.core.config import settings

            db_override.api_base = settings.llm_base_url
            db_override.api_key = settings.llm_api_key
        return await self.llm.resolve_cfg(task_type, db_override)

    async def stream(
        self, task_type: str, messages: list[dict[str, str]]
    ) -> AsyncIterator[str]:
        cfg = await self.resolve(task_type)
        async for chunk in self.llm.stream(messages, cfg):
            yield chunk

    async def complete(
        self, task_type: str, messages: list[dict[str, str]]
    ) -> str:
        cfg = await self.resolve(task_type)
        return await self.llm.complete(messages, cfg)


gateway = ModelGateway(provider)
