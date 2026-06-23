"""伏笔与冲突登记模型。"""
from __future__ import annotations

from typing import Any, Optional

from sqlalchemy import JSON, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class Foreshadow(Base, TimestampMixin):
    __tablename__ = "foreshadow"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("project.id", ondelete="CASCADE"), nullable=False
    )
    fs_id: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    tier: Mapped[str] = mapped_column(String(20), default="Tier-2", nullable=False)
    status: Mapped[str] = mapped_column(
        Enum("埋设", "推进", "回收", "逾期", name="foreshadow_status_enum"),
        default="埋设",
        nullable=False,
    )
    setup_chapter_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    payoff_chapter_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    project: Mapped["Project"] = relationship(back_populates="foreshadows")


class Conflict(Base, TimestampMixin):
    __tablename__ = "conflict"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("project.id", ondelete="CASCADE"), nullable=False
    )
    conflict_id: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    status: Mapped[str] = mapped_column(
        Enum("未开始", "进行中", "已解决", "搁置", name="conflict_status_enum"),
        default="未开始",
        nullable=False,
    )
    related_chapters: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=list)
    stage: Mapped[str] = mapped_column(String(50), default="初始", nullable=False)

    project: Mapped["Project"] = relationship(back_populates="conflicts")
