"""应用配置：从 .env 读取 LLM key 与应用设置。"""
from __future__ import annotations

from functools import lru_cache
from typing import List

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ===== LLM 默认配置（OpenAI 兼容）=====
    llm_api_key: str = ""
    llm_base_url: str = "https://api.deepseek.com/v1"
    llm_model: str = "deepseek-chat"

    # 按任务类型覆盖（留空回退默认）
    llm_model_outline: str = ""
    llm_model_chapter: str = ""

    # ===== 应用 =====
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    app_debug: bool = True
    cors_origins: str = "http://localhost:5173,http://localhost:4173"

    # ===== 数据库 =====
    database_url: str = "sqlite+aiosqlite:///./data/novel.db"

    @field_validator("cors_origins")
    @classmethod
    def _normalize_cors(cls, v: str) -> str:
        return v.strip()

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    def model_for_task(self, task_type: str) -> str:
        """按任务类型解析模型，回退默认。"""
        mapping = {
            "outline": self.llm_model_outline,
            "chapter": self.llm_model_chapter,
        }
        return mapping.get(task_type, "") or self.llm_model

    def has_llm_key(self) -> bool:
        return bool(self.llm_api_key)


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
