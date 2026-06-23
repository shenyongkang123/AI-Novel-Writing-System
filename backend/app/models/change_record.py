"""12 类变更声明记录模型。

每章门禁通过后的 CHANGES 落库。幂等键 (chapter_id, change_type, target, op)。
"""
from __future__ import annotations

from typing import Any, Optional

from sqlalchemy import JSON, Boolean, Enum, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin

# 12 类变更类型（MVP 使用子集，保留全部枚举）
CHANGE_TYPES = (
    "char_state",        # 角色状态变化
    "char_location",     # 角色移动
    "char_appearance",   # 外貌变化
    "char_relation",     # 关系变化
    "conflict_progress", # 冲突进度
    "foreshadow_state",  # 伏笔动作
    "item_state",        # 物品流转
    "plot_node",         # 新剧情节点
    "location_state",    # 地点状态变化
    "faction_state",     # 势力状态变化
    "timeline",          # 时间推进
    "event_memory",      # 事件记忆
)


class ChangeRecord(Base, TimestampMixin):
    __tablename__ = "change_record"
    __table_args__ = (
        # 幂等键：同一章节同类型同目标同操作只应用一次
        UniqueConstraint("chapter_id", "change_type", "target", "op", name="uq_change_idempotent"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("project.id", ondelete="CASCADE"), nullable=False
    )
    chapter_id: Mapped[int] = mapped_column(
        ForeignKey("chapter.id", ondelete="CASCADE"), nullable=False
    )
    change_type: Mapped[str] = mapped_column(
        Enum(*CHANGE_TYPES, name="change_type_enum"), nullable=False
    )
    op: Mapped[str] = mapped_column(
        Enum("create", "update", "delete", name="change_op_enum"), nullable=False
    )
    target: Mapped[str] = mapped_column(String(100), nullable=False)
    before: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=dict)
    after: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=dict)
    applied: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    rejected: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    reject_reason: Mapped[Optional[str]] = mapped_column(String(500), default=None)
    applied_snapshot_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    chapter: Mapped["Chapter"] = relationship(back_populates="change_records")
