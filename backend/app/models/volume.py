"""卷纲模型。"""
from __future__ import annotations

from typing import Any, List, Optional

from sqlalchemy import JSON, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class Volume(Base, TimestampMixin):
    __tablename__ = "volume"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    outline_id: Mapped[int] = mapped_column(
        ForeignKey("outline.id", ondelete="CASCADE"), nullable=False
    )
    project_id: Mapped[int] = mapped_column(
        ForeignKey("project.id", ondelete="CASCADE"), nullable=False
    )
    volume_no: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(200), default="", nullable=False)
    # 本卷目标
    goal: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=dict)
    # 主要冲突
    main_conflicts: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=list)
    # 关键事件
    key_events: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=list)
    # 出场角色（角色名/id 列表）
    characters: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=list)
    # 爽点节点
    shuang_points: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=list)
    # 卷纲正文
    content: Mapped[str] = mapped_column(Text, default="", nullable=False)
    status: Mapped[str] = mapped_column(
        Enum("草稿", "生效", "冻结", name="volume_status"), default="草稿", nullable=False
    )

    outline: Mapped["Outline"] = relationship(back_populates="volumes")
    project: Mapped["Project"] = relationship(back_populates="volumes")
    chapter_outlines: Mapped[List["ChapterOutline"]] = relationship(
        back_populates="volume", cascade="all, delete-orphan",
        order_by="ChapterOutline.chapter_no",
    )
    chapters: Mapped[List["Chapter"]] = relationship(
        back_populates="volume", cascade="all, delete-orphan",
        order_by="Chapter.chapter_no",
    )
