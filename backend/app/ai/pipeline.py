"""自研 async pipeline：节点编排。

线性流程：M5灵感 → M6大纲 → M8分卷 → M10章纲 → M12章节 → M13门禁 → M15状态追踪。
每个节点是 async 生成器，yield SSE 事件字符串。
workflow_runs 表记录节点状态，支持断点续跑。
"""
from __future__ import annotations

import logging
from datetime import datetime
from typing import AsyncIterator, Optional

from sqlalchemy import select

from app.ai.gateway import gateway
from app.ai.prompts import (
    CHAPTER_OUTLINE_PROMPT,
    CHAPTER_PROMPT,
    INSPIRATION_PROMPT,
    OUTLINE_PROMPT,
    VOLUME_PROMPT,
)
from app.ai import sse as sse_mod
from app.ai.structured import split_content_and_changes, parse_json_to, parse_changes, extract_json
from app.core.database import get_write_session, AsyncSessionLocal
from app.models import (
    Chapter,
    ChapterOutline,
    FactSnapshot,
    Outline,
    Project,
    Volume,
    WorkflowRun,
)
from app.schemas.ai import InspirationResult, OutlineResult

logger = logging.getLogger("novel.ai.pipeline")


async def _record_workflow(
    project_id: int | None,
    chapter_id: int | None,
    graph_name: str,
    node: str,
    status: str,
    error: str | None = None,
) -> None:
    """记录工作流节点状态。"""
    try:
        async with get_write_session() as wdb:
            run = WorkflowRun(
                project_id=project_id,
                chapter_id=chapter_id,
                graph_name=graph_name,
                node=node,
                status=status,
                error=error,
                started_at=datetime.utcnow().isoformat() if status == "运行中" else None,
                finished_at=datetime.utcnow().isoformat() if status in ("完成", "失败") else None,
            )
            wdb.add(run)
    except Exception as e:
        logger.warning("记录工作流失败: %s", e)


# ===== M5 灵感变现 =====
async def run_inspiration(
    project_id: int, seed: str, genre: str = ""
) -> AsyncIterator[str]:
    """M5 灵感变现：流式生成故事主线设定。"""
    await _record_workflow(project_id, None, "inspiration", "M5", "运行中")
    yield sse_mod.evt_node("M5_灵感变现", "运行中")

    prompt = INSPIRATION_PROMPT.render(seed=seed, genre=genre)
    messages = [{"role": "user", "content": prompt}]

    full_text = ""
    try:
        async for token in gateway.stream("inspiration", messages):
            full_text += token
            yield sse_mod.evt_delta(token)
    except Exception as e:
        await _record_workflow(project_id, None, "inspiration", "M5", "失败", str(e))
        yield sse_mod.evt_error(str(e))
        return

    # 解析结构化结果
    result = parse_json_to(full_text, InspirationResult)
    payload = result.model_dump() if result else {"raw": full_text}

    # 落库到 project.inspiration_seed
    try:
        async with get_write_session() as wdb:
            p = await wdb.get(Project, project_id)
            if p:
                p.inspiration_seed = payload
                if result and result.genre:
                    p.genre = result.genre
                if result and result.main_plot:
                    p.summary = result.main_plot[:200]
        await _record_workflow(project_id, None, "inspiration", "M5", "完成")
    except Exception as e:
        await _record_workflow(project_id, None, "inspiration", "M5", "失败", str(e))

    yield sse_mod.sse("inspiration_result", payload)
    yield sse_mod.evt_done(payload)


# ===== M6 大纲设计 =====
async def run_outline(project_id: int) -> AsyncIterator[str]:
    """M6 大纲设计：基于灵感生成大纲。"""
    await _record_workflow(project_id, None, "outline", "M6", "运行中")
    yield sse_mod.evt_node("M6_大纲设计", "运行中")

    async with AsyncSessionLocal() as db:
        project = await db.get(Project, project_id)
        if not project:
            yield sse_mod.evt_error("项目不存在")
            return
        inspiration = project.inspiration_seed or {}
        existing = project.five_rules or {}

    prompt = OUTLINE_PROMPT.render(
        inspiration=_fmt_json(inspiration),
        existing_rules=_fmt_json(existing) if existing else "",
    )
    messages = [{"role": "user", "content": prompt}]

    full_text = ""
    try:
        async for token in gateway.stream("outline", messages):
            full_text += token
            yield sse_mod.evt_delta(token)
    except Exception as e:
        await _record_workflow(project_id, None, "outline", "M6", "失败", str(e))
        yield sse_mod.evt_error(str(e))
        return

    result = parse_json_to(full_text, OutlineResult)
    payload = result.model_dump() if result else {"raw": full_text}

    try:
        async with get_write_session() as wdb:
            # 创建/更新大纲
            res = await wdb.execute(select(Outline).where(Outline.project_id == project_id))
            outline = res.scalars().first()
            if not outline:
                outline = Outline(project_id=project_id, version=1)
                wdb.add(outline)
            if result:
                outline.five_rules = result.five_rules.model_dump()
                outline.main_plot = result.main_plot
                outline.volume_plan = result.volume_plan
                outline.shuang_rhythm = result.shuang_rhythm
                outline.status = "生效"
            # 更新项目五大规则缓存
            p = await wdb.get(Project, project_id)
            if p and result:
                p.five_rules = result.five_rules.model_dump()
        await _record_workflow(project_id, None, "outline", "M6", "完成")
    except Exception as e:
        await _record_workflow(project_id, None, "outline", "M6", "失败", str(e))

    yield sse_mod.sse("outline_result", payload)
    yield sse_mod.evt_done(payload)


# ===== M8 分卷扩写 =====
async def run_volume_expand(volume_id: int) -> AsyncIterator[str]:
    """M8 分卷扩写。"""
    async with AsyncSessionLocal() as db:
        volume = await db.get(Volume, volume_id)
        if not volume:
            yield sse_mod.evt_error("卷不存在")
            return
        outline = await db.get(Outline, volume.outline_id)
        project = await db.get(Project, volume.project_id)

    await _record_workflow(volume.project_id, None, "volume", "M8", "运行中")
    yield sse_mod.evt_node(f"M8_分卷扩写(第{volume.volume_no}卷)", "运行中")

    vp_item = None
    if outline and outline.volume_plan:
        for vp in outline.volume_plan:
            if str(vp.get("volume_no")) == str(volume.volume_no):
                vp_item = vp
                break

    prompt = VOLUME_PROMPT.render(
        volume_no=volume.volume_no,
        main_plot=outline.main_plot if outline else "",
        five_rules=_fmt_json(outline.five_rules) if outline else "",
        volume_plan=_fmt_json(vp_item or {}),
    )

    full_text = ""
    try:
        async for token in gateway.stream("volume", [{"role": "user", "content": prompt}]):
            full_text += token
            yield sse_mod.evt_delta(token)
    except Exception as e:
        await _record_workflow(volume.project_id, None, "volume", "M8", "失败", str(e))
        yield sse_mod.evt_error(str(e))
        return

    # 解析并落库
    data = _try_parse_json(full_text)
    try:
        async with get_write_session() as wdb:
            v = await wdb.get(Volume, volume_id)
            if v:
                if data:
                    if data.get("title"):
                        v.title = data["title"]
                    v.goal = data.get("goal", {})
                    v.main_conflicts = data.get("main_conflicts", [])
                    v.key_events = data.get("key_events", [])
                    v.characters = data.get("characters", [])
                    v.shuang_points = data.get("shuang_points", [])
                    v.content = data.get("content", "")
                    v.status = "生效"
        await _record_workflow(volume.project_id, None, "volume", "M8", "完成")
    except Exception as e:
        await _record_workflow(volume.project_id, None, "volume", "M8", "失败", str(e))

    yield sse_mod.sse("volume_result", data or {"raw": full_text})
    yield sse_mod.evt_done(data or {"raw": full_text})


# ===== M10 章纲扩写 =====
async def run_chapter_outline_expand(volume_id: int, chapter_no: int) -> AsyncIterator[str]:
    """M10 章纲扩写。"""
    async with AsyncSessionLocal() as db:
        volume = await db.get(Volume, volume_id)
        if not volume:
            yield sse_mod.evt_error("卷不存在")
            return
        outline = await db.get(Outline, volume.outline_id)
        # 上一章摘要
        prev_summary = ""
        if chapter_no > 1:
            res = await db.execute(
                select(ChapterOutline)
                .where(ChapterOutline.volume_id == volume_id, ChapterOutline.chapter_no == chapter_no - 1)
            )
            prev = res.scalars().first()
            if prev:
                prev_summary = prev.content[:300]

    await _record_workflow(volume.project_id, None, "chapter_outline", "M10", "运行中")
    yield sse_mod.evt_node(f"M10_章纲扩写(第{chapter_no}章)", "运行中")

    prompt = CHAPTER_OUTLINE_PROMPT.render(
        chapter_no=chapter_no,
        volume_content=volume.content,
        five_rules_brief=_fmt_json(outline.five_rules) if outline else "",
        prev_summary=prev_summary,
    )

    full_text = ""
    try:
        async for token in gateway.stream("chapter_outline", [{"role": "user", "content": prompt}]):
            full_text += token
            yield sse_mod.evt_delta(token)
    except Exception as e:
        await _record_workflow(volume.project_id, None, "chapter_outline", "M10", "失败", str(e))
        yield sse_mod.evt_error(str(e))
        return

    data = _try_parse_json(full_text)
    co_id = None
    try:
        async with get_write_session() as wdb:
            co = ChapterOutline(
                volume_id=volume_id,
                chapter_no=chapter_no,
                title=data.get("title", f"第{chapter_no}章") if data else f"第{chapter_no}章",
                goal=data.get("goal", {}) if data else {},
                scenes=data.get("scenes", []) if data else [],
                entities=data.get("entities", {}) if data else {},
                emotion_curve=data.get("emotion_curve", []) if data else [],
                chapter_hook=data.get("chapter_hook", "") if data else "",
                content=data.get("content", "") if data else "",
                status="生效",
            )
            wdb.add(co)
            await wdb.flush()
            co_id = co.id
        await _record_workflow(volume.project_id, None, "chapter_outline", "M10", "完成")
    except Exception as e:
        await _record_workflow(volume.project_id, None, "chapter_outline", "M10", "失败", str(e))

    payload = data or {"raw": full_text}
    if co_id:
        payload["chapter_outline_id"] = co_id
    yield sse_mod.sse("chapter_outline_result", payload)
    yield sse_mod.evt_done(payload)


# ===== 工具函数 =====
def _fmt_json(obj) -> str:
    import json
    if not obj:
        return ""
    if isinstance(obj, str):
        return obj
    return json.dumps(obj, ensure_ascii=False, indent=2, default=str)


def _try_parse_json(text: str) -> dict | None:
    """尝试从文本提取 JSON dict。"""
    raw = extract_json(text)
    if not raw:
        return None
    import json
    try:
        data = json.loads(raw)
        return data if isinstance(data, dict) else None
    except ValueError:
        return None
