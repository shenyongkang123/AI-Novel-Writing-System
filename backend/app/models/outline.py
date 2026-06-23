"""大纲模型（1项目1大纲，可多版本）。"""
from __future__ import annotations

from typing import Any, List, Optional

from sqlalchemy import JSON, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class Outline(Base, TimestampMixin):
    __tablename__ = "outline"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("project.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    status: Mapped[str] = mapped_column(
        Enum("草稿", "生效", name="outline_status"), default="草稿", nullable=False
    )
    # 主线/背景/爽点节奏/分卷规划
    content: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=dict)
    # 故事主线
    main_plot: Mapped[str] = mapped_column(Text, default="", nullable=False)
    # 分卷规划
    volume_plan: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=list)
    # 爽点节奏图
    shuang_rhythm: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=list)
    # 五大规则汇总（世界观/角色/势力/地点/剧情）
    five_rules: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=dict)

    project: Mapped["Project"] = relationship(back_populates="outline")
    volumes: Mapped[List["Volume"]] = relationship(
        back_populates="outline", cascade="all, delete-orphan", order_by="Volume.volume_no"
    )
