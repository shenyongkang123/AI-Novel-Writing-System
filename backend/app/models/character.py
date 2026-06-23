"""角色模型（五大规则之一，借鉴 InkAI Big Five）。"""
from __future__ import annotations

from typing import Any, Optional

from sqlalchemy import JSON, Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class Character(Base, TimestampMixin):
    __tablename__ = "character"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("project.id", ondelete="CASCADE"), nullable=False
    )
    # 角色 id（用于快照引用，如 c1, c2）
    char_id: Mapped[str] = mapped_column(String(50), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    role_type: Mapped[str] = mapped_column(
        Enum("主角", "配角", "功能角色", name="role_type_enum"),
        default="配角",
        nullable=False,
    )
    # Big Five 人格
    big_five: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=dict)
    # 职业特征
    profession_trait: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=dict)
    # 外貌档案（防描写矛盾）
    appearance: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=dict)
    # 能力清单（境界/等级）
    ability: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=dict)
    # 硬约束规则（"张三畏火"）
    rules: Mapped[str] = mapped_column(Text, default="", nullable=False)
    # 关系网
    relationships: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=dict)
    # 性格标签
    personality_tags: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=list)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)

    project: Mapped["Project"] = relationship(back_populates="characters")
