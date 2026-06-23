"""项目模型。"""
from __future__ import annotations

from typing import Any, List, Optional

from sqlalchemy import JSON, Enum, Float, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class Project(Base, TimestampMixin):
    __tablename__ = "project"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    genre: Mapped[str] = mapped_column(String(100), default="", nullable=False)
    platform_target: Mapped[str] = mapped_column(String(100), default="", nullable=False)
    status: Mapped[str] = mapped_column(
        Enum("构思", "连载中", "完结", name="project_status"),
        default="构思",
        nullable=False,
    )
    # M5 灵感变现产出（灵感片段、扩展故事主线、核心冲突、主角雏形、卖点定位）
    inspiration_seed: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=dict)
    # 五大规则汇总缓存
    five_rules: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=dict)
    # 本项目模型路由覆盖
    model_routing_config: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, default=dict)
    # 概要
    summary: Mapped[str] = mapped_column(Text, default="", nullable=False)

    # 关系
    outline: Mapped[Optional["Outline"]] = relationship(
        back_populates="project", uselist=False, cascade="all, delete-orphan"
    )
    volumes: Mapped[List["Volume"]] = relationship(
        back_populates="project", cascade="all, delete-orphan", order_by="Volume.volume_no"
    )
    characters: Mapped[List["Character"]] = relationship(
        back_populates="project", cascade="all, delete-orphan"
    )
    factions: Mapped[List["Faction"]] = relationship(
        back_populates="project", cascade="all, delete-orphan"
    )
    locations: Mapped[List["Location"]] = relationship(
        back_populates="project", cascade="all, delete-orphan"
    )
    worldviews: Mapped[List["Worldview"]] = relationship(
        back_populates="project", cascade="all, delete-orphan"
    )
    plot_rules: Mapped[List["PlotRule"]] = relationship(
        back_populates="project", cascade="all, delete-orphan"
    )
    foreshadows: Mapped[List["Foreshadow"]] = relationship(
        back_populates="project", cascade="all, delete-orphan"
    )
    conflicts: Mapped[List["Conflict"]] = relationship(
        back_populates="project", cascade="all, delete-orphan"
    )
