"""章纲模型。"""
from __future__ import annotations

from typing import Any, List, Optional

from sqlalchemy import JSON, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class ChapterOutline(Base, TimestampMixin):
    __tablename__ = "chapter_outline"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    volume_id: Mapped[int] = mapped_column(
        ForeignKey("volume.id", ondelete="CASCADE"), nullable=False
    )
    chapter_no: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(200), default="", nullable=False)
    # 章节目标
    goal: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=dict)
    # 场景编排
    scenes: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=list)
    # 出场实体（角色/势力/地点 id）
    entities: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=dict)
    # 情绪曲线
    emotion_curve: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=list)
    # 章尾钩子
    chapter_hook: Mapped[str] = mapped_column(Text, default="", nullable=False)
    # 章纲正文
    content: Mapped[str] = mapped_column(Text, default="", nullable=False)
    status: Mapped[str] = mapped_column(
        Enum("草稿", "生效", name="chapter_outline_status"), default="草稿", nullable=False
    )

    volume: Mapped["Volume"] = relationship(back_populates="chapter_outlines")
    chapter: Mapped[Optional["Chapter"]] = relationship(
        back_populates="chapter_outline", uselist=False, cascade="all, delete-orphan"
    )
