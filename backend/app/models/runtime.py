"""模型配置与工作流运行记录。"""
from __future__ import annotations

from typing import Any, Optional

from sqlalchemy import JSON, Enum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin

# 任务类型
TASK_TYPES = (
    "inspiration",       # 灵感变现
    "outline",           # 大纲设计
    "volume",            # 分卷扩写
    "chapter_outline",   # 章纲扩写
    "chapter",           # 章节扩写
    "guard",             # 门禁
    "state_extract",     # 状态提取
)


class ModelConfig(Base, TimestampMixin):
    __tablename__ = "model_config"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    task_type: Mapped[str] = mapped_column(
        Enum(*TASK_TYPES, name="task_type_enum"), unique=True, nullable=False
    )
    provider: Mapped[str] = mapped_column(String(50), default="openai-compatible", nullable=False)
    model_name: Mapped[str] = mapped_column(String(100), default="", nullable=False)
    api_base: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    api_key_ref: Mapped[str] = mapped_column(String(100), default="default", nullable=False)
    temperature: Mapped[float] = mapped_column(Float, default=0.8, nullable=False)
    max_tokens: Mapped[int] = mapped_column(Integer, default=4096, nullable=False)
    enabled: Mapped[bool] = mapped_column(default=True, nullable=False)


class WorkflowRun(Base, TimestampMixin):
    __tablename__ = "workflow_run"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    project_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("project.id", ondelete="SET NULL"), nullable=True
    )
    chapter_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("chapter.id", ondelete="SET NULL"), nullable=True
    )
    graph_name: Mapped[str] = mapped_column(String(100), nullable=False)
    node: Mapped[str] = mapped_column(String(50), nullable=False)
    status: Mapped[str] = mapped_column(
        Enum("运行中", "完成", "失败", "中断", name="workflow_status_enum"),
        default="运行中",
        nullable=False,
    )
    # 输入输出引用（表名+id）
    input_ref: Mapped[Optional[str]] = mapped_column(String(200), default=None)
    output_ref: Mapped[Optional[str]] = mapped_column(String(200), default=None)
    # 状态快照
    state: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=dict)
    error: Mapped[Optional[str]] = mapped_column(Text, default=None)
    started_at: Mapped[Optional[str]] = mapped_column(String(30), default=None)
    finished_at: Mapped[Optional[str]] = mapped_column(String(30), default=None)
