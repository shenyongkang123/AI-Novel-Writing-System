"""势力 / 地点 / 世界观 / 剧情规则模型（五大规则）。"""
from __future__ import annotations

from typing import Any, Optional

from sqlalchemy import JSON, Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class Faction(Base, TimestampMixin):
    __tablename__ = "faction"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("project.id", ondelete="CASCADE"), nullable=False
    )
    faction_id: Mapped[str] = mapped_column(String(50), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="活跃", nullable=False)
    rules: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=dict)

    project: Mapped["Project"] = relationship(back_populates="factions")


class Location(Base, TimestampMixin):
    __tablename__ = "location"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("project.id", ondelete="CASCADE"), nullable=False
    )
    location_id: Mapped[str] = mapped_column(String(50), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    features: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=dict)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="正常", nullable=False)
    rules: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=dict)

    project: Mapped["Project"] = relationship(back_populates="locations")


class Worldview(Base, TimestampMixin):
    __tablename__ = "worldview"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("project.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    # 硬约束（"凡人不可飞行"等不可违反规则）
    hard_constraints: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=list)

    project: Mapped["Project"] = relationship(back_populates="worldviews")


class PlotRule(Base, TimestampMixin):
    __tablename__ = "plot_rule"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("project.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    constraints: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=dict)

    project: Mapped["Project"] = relationship(back_populates="plot_rules")
