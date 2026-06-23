"""LLM Provider：OpenAI 兼容流式客户端。

支持 OpenAI / DeepSeek / Kimi(Moonshot) 等 OpenAI 兼容接口。
按 task_type 路由到不同模型配置。仅真实模型模式。
"""
from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import AsyncIterator, Optional

from openai import AsyncOpenAI

from app.core.config import settings

logger = logging.getLogger("novel.ai.provider")


@dataclass
class ModelCfg:
    """解析后的模型配置。"""

    task_type: str
    model: str
    api_base: str
    api_key: str
    temperature: float
    max_tokens: int


class LLMProvider:
    """OpenAI 兼容流式 LLM 客户端。"""

    def __init__(self) -> None:
        self._clients: dict[str, AsyncOpenAI] = {}

    def _get_client(self, api_base: str, api_key: str) -> AsyncOpenAI:
        cache_key = f"{api_base}::{api_key[:8]}"
        if cache_key not in self._clients:
            self._clients[cache_key] = AsyncOpenAI(
                base_url=api_base, api_key=api_key, timeout=120.0
            )
        return self._clients[cache_key]

    async def resolve_cfg(self, task_type: str, db_override: ModelCfg | None = None) -> ModelCfg:
        """解析模型配置：DB 覆盖 > .env 默认。"""
        if db_override and db_override.model:
            return db_override

        model = settings.model_for_task(task_type)
        return ModelCfg(
            task_type=task_type,
            model=model,
            api_base=settings.llm_base_url,
            api_key=settings.llm_api_key,
            temperature=_default_temperature(task_type),
            max_tokens=_default_max_tokens(task_type),
        )

    async def stream(
        self,
        messages: list[dict[str, str]],
        cfg: ModelCfg,
    ) -> AsyncIterator[str]:
        """流式生成，逐 token yield 文本片段。"""
        if not cfg.api_key:
            raise RuntimeError(
                "未配置 LLM API Key。请在 backend/.env 中设置 LLM_API_KEY（OpenAI 兼容，"
                "支持 DeepSeek/Kimi/OpenAI）。参考 .env.example。"
            )
        client = self._get_client(cfg.api_base, cfg.api_key)
        logger.info(
            "LLM 调用 task=%s model=%s base=%s",
            cfg.task_type, cfg.model, cfg.api_base,
        )
        stream = await client.chat.completions.create(
            model=cfg.model,
            messages=messages,
            temperature=cfg.temperature,
            max_tokens=cfg.max_tokens,
            stream=True,
        )
        async for chunk in stream:
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta
            if delta and delta.content:
                yield delta.content

    async def complete(self, messages: list[dict[str, str]], cfg: ModelCfg) -> str:
        """非流式完整返回（用于结构化输出场景）。"""
        if not cfg.api_key:
            raise RuntimeError(
                "未配置 LLM API Key。请在 backend/.env 中设置 LLM_API_KEY。"
            )
        client = self._get_client(cfg.api_base, cfg.api_key)
        resp = await client.chat.completions.create(
            model=cfg.model,
            messages=messages,
            temperature=cfg.temperature,
            max_tokens=cfg.max_tokens,
            stream=False,
        )
        return resp.choices[0].message.content or ""


def _default_temperature(task_type: str) -> float:
    """按任务类型给默认温度。"""
    return {
        "inspiration": 0.9,
        "outline": 0.7,
        "volume": 0.7,
        "chapter_outline": 0.7,
        "chapter": 0.85,
        "guard": 0.2,
        "state_extract": 0.2,
    }.get(task_type, 0.8)


def _default_max_tokens(task_type: str) -> int:
    """按任务类型给默认 max_tokens。"""
    if task_type == "chapter":
        return 4096
    if task_type in ("outline", "volume"):
        return 4096
    return 2048


provider = LLMProvider()
