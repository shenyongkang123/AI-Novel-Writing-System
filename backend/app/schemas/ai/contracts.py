"""AI 结构化输出契约（Pydantic 约束 LLM 产出）。

章节正文后追加 ---CHANGES--- 分隔的 JSON，符合 Change 契约。
"""
from __future__ import annotations

from typing import Any, Literal, Optional

from pydantic import BaseModel, Field


# 12 类变更类型
ChangeType = Literal[
    "char_state",
    "char_location",
    "char_appearance",
    "char_relation",
    "conflict_progress",
    "foreshadow_state",
    "item_state",
    "plot_node",
    "location_state",
    "faction_state",
    "timeline",
    "event_memory",
]

ChangeOp = Literal["create", "update", "delete"]


class Change(BaseModel):
    """单条变更声明。"""

    type: ChangeType
    op: ChangeOp
    target: str = Field(..., description="实体 id，如 c1/f3/it5")
    before: Optional[dict[str, Any]] = Field(default=None, description="旧值")
    after: dict[str, Any] = Field(default_factory=dict, description="新值")


class ChangeSet(BaseModel):
    """一组变更声明。"""

    changes: list[Change] = Field(default_factory=list)


# ===== 6 维快照视图 =====
class CharState(BaseModel):
    realm: Optional[str] = Field(default=None, description="境界/等级")
    abilities: list[str] = Field(default_factory=list)
    mood: Optional[str] = None
    key_event: Optional[str] = None


class ForeshadowState(BaseModel):
    status: Literal["planted", "advanced", "resolved"] = "planted"
    chapter: Optional[int] = None


# ===== 灵感变现产出 =====
class InspirationResult(BaseModel):
    main_plot: str = Field(..., description="故事主线")
    core_conflict: str = Field("", description="核心冲突")
    protagonist: str = Field("", description="主角雏形")
    selling_point: str = Field("", description="卖点定位")
    genre: str = Field("", description="题材")


# ===== 大纲产出 =====
class FiveRules(BaseModel):
    worldview: str = ""
    characters: str = ""
    factions: str = ""
    locations: str = ""
    plot: str = ""


class OutlineResult(BaseModel):
    five_rules: FiveRules = Field(default_factory=FiveRules)
    main_plot: str = ""
    volume_plan: list[dict[str, Any]] = Field(default_factory=list)
    shuang_rhythm: list[dict[str, Any]] = Field(default_factory=list)
