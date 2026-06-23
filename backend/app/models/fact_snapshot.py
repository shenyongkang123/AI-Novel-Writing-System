"""6 维事实快照模型（状态驱动核心）。

每章生成并门禁通过后，维护一份 6 维快照。下一章读取最新快照字段注入 prompt，
不依赖 LLM 记忆。prev_snapshot_id 形成链式回溯。
"""
from __future__ import annotations

from typing import Any, Optional

from sqlalchemy import JSON, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class FactSnapshot(Base, TimestampMixin):
    __tablename__ = "fact_snapshot"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("project.id", ondelete="CASCADE"), nullable=False
    )
    chapter_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("chapter.id", ondelete="SET NULL"), nullable=True
    )
    snapshot_no: Mapped[int] = mapped_column(Integer, nullable=False)
    prev_snapshot_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # ===== 6 维（MVP）=====
    # 维1: 角色状态 {char_id: {境界/能力/心理状态/关键事件}}
    char_state: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=dict)
    # 维2: 角色位置 {char_id: location_name}
    char_location: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=dict)
    # 维3: 角色外貌 {char_id: {发色/瞳色/外观/性格标签}}
    char_appearance: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=dict)
    # 维4: 冲突进度 {conflict_id: {stage, progress, status}}
    conflict_progress: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=dict)
    # 维5: 伏笔状态 {fs_id: {status: planted|advanced|resolved, chapter}}
    foreshadow_state: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=dict)
    # 维6: 物品状态 {item_id: {owner, location, status}}
    item_state: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=dict)

    chapter: Mapped[Optional["Chapter"]] = relationship(back_populates="snapshot")

    def to_view_dict(self) -> dict[str, Any]:
        """返回 6 维视图字典。"""
        return {
            "char_state": self.char_state or {},
            "char_location": self.char_location or {},
            "char_appearance": self.char_appearance or {},
            "conflict_progress": self.conflict_progress or {},
            "foreshadow_state": self.foreshadow_state or {},
            "item_state": self.item_state or {},
        }
