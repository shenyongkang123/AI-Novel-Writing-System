"""API 请求/响应 Schema。"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


# ===== 通用 =====
class ORMBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class IDResp(ORMBase):
    id: int


# ===== 项目 =====
class ProjectCreate(BaseModel):
    title: str
    genre: str = ""
    platform_target: str = ""
    summary: str = ""


class ProjectUpdate(BaseModel):
    title: Optional[str] = None
    genre: Optional[str] = None
    platform_target: Optional[str] = None
    status: Optional[str] = None
    summary: Optional[str] = None
    inspiration_seed: Optional[dict[str, Any]] = None
    five_rules: Optional[dict[str, Any]] = None


class ProjectResp(ORMBase):
    id: int
    title: str
    genre: str
    platform_target: str
    status: str
    summary: str
    inspiration_seed: Optional[dict[str, Any]] = None
    five_rules: Optional[dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime


class ProjectBrief(ORMBase):
    id: int
    title: str
    genre: str
    status: str
    summary: str


# ===== 大纲 =====
class OutlineUpdate(BaseModel):
    main_plot: Optional[str] = None
    volume_plan: Optional[list[Any]] = None
    shuang_rhythm: Optional[list[Any]] = None
    five_rules: Optional[dict[str, Any]] = None
    content: Optional[dict[str, Any]] = None
    status: Optional[str] = None


class OutlineResp(ORMBase):
    id: int
    project_id: int
    version: int
    status: str
    main_plot: str
    volume_plan: Optional[list[Any]] = None
    shuang_rhythm: Optional[list[Any]] = None
    five_rules: Optional[dict[str, Any]] = None
    content: Optional[dict[str, Any]] = None
    created_at: datetime


# ===== 卷 =====
class VolumeCreate(BaseModel):
    volume_no: int
    title: str = ""


class VolumeUpdate(BaseModel):
    title: Optional[str] = None
    goal: Optional[dict[str, Any]] = None
    main_conflicts: Optional[list[Any]] = None
    key_events: Optional[list[Any]] = None
    characters: Optional[list[Any]] = None
    shuang_points: Optional[list[Any]] = None
    content: Optional[str] = None
    status: Optional[str] = None


class VolumeResp(ORMBase):
    id: int
    project_id: int
    outline_id: int
    volume_no: int
    title: str
    goal: Optional[dict[str, Any]] = None
    main_conflicts: Optional[list[Any]] = None
    key_events: Optional[list[Any]] = None
    characters: Optional[list[Any]] = None
    shuang_points: Optional[list[Any]] = None
    content: str
    status: str
    created_at: datetime


# ===== 章纲 =====
class ChapterOutlineCreate(BaseModel):
    chapter_no: int
    title: str = ""


class ChapterOutlineUpdate(BaseModel):
    title: Optional[str] = None
    goal: Optional[dict[str, Any]] = None
    scenes: Optional[list[Any]] = None
    entities: Optional[dict[str, Any]] = None
    emotion_curve: Optional[list[Any]] = None
    chapter_hook: Optional[str] = None
    content: Optional[str] = None
    status: Optional[str] = None


class ChapterOutlineResp(ORMBase):
    id: int
    volume_id: int
    chapter_no: int
    title: str
    goal: Optional[dict[str, Any]] = None
    scenes: Optional[list[Any]] = None
    entities: Optional[dict[str, Any]] = None
    emotion_curve: Optional[list[Any]] = None
    chapter_hook: str
    content: str
    status: str
    created_at: datetime


# ===== 章节 =====
class ChapterUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    status: Optional[str] = None


class ChapterResp(ORMBase):
    id: int
    volume_id: int
    chapter_outline_id: Optional[int] = None
    chapter_no: int
    title: str
    content: str
    word_count: int
    status: str
    current_version_id: Optional[int] = None
    gate_result: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class ChapterVersionResp(ORMBase):
    id: int
    chapter_id: int
    version_no: int
    content: str
    source: str
    ai_score: Optional[dict[str, Any]] = None
    created_at: datetime


# ===== 设定实体 =====
class CharacterCreate(BaseModel):
    char_id: str
    name: str
    role_type: str = "配角"
    big_five: dict[str, Any] = Field(default_factory=dict)
    appearance: dict[str, Any] = Field(default_factory=dict)
    ability: dict[str, Any] = Field(default_factory=dict)
    rules: str = ""
    personality_tags: list[str] = Field(default_factory=list)
    description: str = ""


class CharacterResp(ORMBase):
    id: int
    project_id: int
    char_id: str
    name: str
    role_type: str
    big_five: Optional[dict[str, Any]] = None
    appearance: Optional[dict[str, Any]] = None
    ability: Optional[dict[str, Any]] = None
    rules: str
    personality_tags: Optional[list[Any]] = None
    description: str


class EntityCreate(BaseModel):
    """通用实体创建（势力/地点/世界观/剧情规则/伏笔/冲突）。"""
    entity_id: Optional[str] = None
    name: str
    description: str = ""
    extra: dict[str, Any] = Field(default_factory=dict)


# ===== 快照与变更 =====
class FactSnapshotResp(ORMBase):
    id: int
    project_id: int
    chapter_id: Optional[int] = None
    snapshot_no: int
    prev_snapshot_id: Optional[int] = None
    char_state: Optional[dict[str, Any]] = None
    char_location: Optional[dict[str, Any]] = None
    char_appearance: Optional[dict[str, Any]] = None
    conflict_progress: Optional[dict[str, Any]] = None
    foreshadow_state: Optional[dict[str, Any]] = None
    item_state: Optional[dict[str, Any]] = None
    created_at: datetime


class ChangeRecordResp(ORMBase):
    id: int
    chapter_id: int
    change_type: str
    op: str
    target: str
    before: Optional[dict[str, Any]] = None
    after: Optional[dict[str, Any]] = None
    applied: bool
    rejected: bool
    reject_reason: Optional[str] = None
    created_at: datetime


# ===== 模型配置 =====
class ModelConfigCreate(BaseModel):
    task_type: str
    model_name: Optional[str] = None
    api_base: Optional[str] = None
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None
    enabled: bool = True


class ModelConfigResp(ORMBase):
    id: int
    task_type: str
    provider: str
    model_name: str
    api_base: str
    temperature: float
    max_tokens: int
    enabled: bool


# ===== 工作流 =====
class WorkflowRunResp(ORMBase):
    id: int
    project_id: Optional[int] = None
    chapter_id: Optional[int] = None
    graph_name: str
    node: str
    status: str
    error: Optional[str] = None
    created_at: datetime


# ===== 生成请求 =====
class InspirationRequest(BaseModel):
    seed: str = Field(..., description="灵感片段")
    genre: str = Field("", description="题材方向")


class GenerateChapterRequest(BaseModel):
    """章节生成请求。"""
    pass  # 使用 path 中的 chapter_id
