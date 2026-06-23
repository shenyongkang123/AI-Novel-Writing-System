"""章节版本模型（每次重写/去AI化产生新版本）。"""
from __future__ import annotations

from typing import Any, Optional

from sqlalchemy import JSON, Enum, ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class ChapterVersion(Base, TimestampMixin):
    __tablename__ = "chapter_version"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    chapter_id: Mapped[int] = mapped_column(
        ForeignKey("chapter.id", ondelete="CASCADE"), nullable=False
    )
    version_no: Mapped[int] = mapped_column(Integer, nullable=False)
    content: Mapped[str] = mapped_column(Text, default="", nullable=False)
    source: Mapped[str] = mapped_column(
        Enum("初稿", "重写", "去AI化", name="chapter_version_source"),
        default="初稿",
        nullable=False,
    )
    # 与上一版 diff
    diff_with_prev: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=dict)
    # AI 评分
    ai_score: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=dict)

    chapter: Mapped["Chapter"] = relationship(back_populates="versions")
