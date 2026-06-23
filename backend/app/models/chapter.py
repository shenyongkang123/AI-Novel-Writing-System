"""章节模型。"""
from __future__ import annotations

from typing import List, Optional

from sqlalchemy import Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class Chapter(Base, TimestampMixin):
    __tablename__ = "chapter"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    volume_id: Mapped[int] = mapped_column(
        ForeignKey("volume.id", ondelete="CASCADE"), nullable=False
    )
    chapter_outline_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("chapter_outline.id", ondelete="SET NULL"), nullable=True
    )
    chapter_no: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(200), default="", nullable=False)
    content: Mapped[str] = mapped_column(Text, default="", nullable=False)
    word_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    status: Mapped[str] = mapped_column(
        Enum(
            "草稿", "生成中", "门禁中", "门禁失败", "解析失败", "已发布", "已冻结",
            name="chapter_status",
        ),
        default="草稿",
        nullable=False,
    )
    current_version_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    # 门禁结果摘要
    gate_result: Mapped[Optional[str]] = mapped_column(Text, default=None)

    volume: Mapped["Volume"] = relationship(back_populates="chapters")
    chapter_outline: Mapped[Optional["ChapterOutline"]] = relationship(back_populates="chapter")
    versions: Mapped[List["ChapterVersion"]] = relationship(
        back_populates="chapter", cascade="all, delete-orphan",
        order_by="ChapterVersion.version_no",
    )
    change_records: Mapped[List["ChangeRecord"]] = relationship(
        back_populates="chapter", cascade="all, delete-orphan"
    )
    snapshot: Mapped[Optional["FactSnapshot"]] = relationship(
        back_populates="chapter", uselist=False, cascade="all, delete-orphan"
    )
