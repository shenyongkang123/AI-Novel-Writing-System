"""M12 章节扩写节点 + M13 门禁 + M15 状态追踪闭环。

智能上下文选择器组装本章任务包 → 章节写作流式生成正文+CHANGES
→ 3 道门禁 → 变更应用生成新快照。
"""
from __future__ import annotations

import logging
from typing import AsyncIterator

from sqlalchemy import select

from app.ai import sse as sse_mod
from app.ai.gateway import gateway
from app.ai.prompts import CHAPTER_PROMPT
from app.ai.structured import split_content_and_changes
from app.core.database import AsyncSessionLocal, get_write_session
from app.models import (
    Chapter,
    ChapterOutline,
    ChapterVersion,
    FactSnapshot,
    Outline,
    Volume,
)
from app.services.snapshot_service import (
    apply_changes_for_chapter,
    get_latest_snapshot_view,
)
from app.ai.pipeline import _record_workflow, _fmt_json

logger = logging.getLogger("novel.ai.nodes.chapter")


async def run_chapter_generation(chapter_id: int) -> AsyncIterator[str]:
    """M12→M13→M15 完整闭环：章节生成 + 门禁 + 状态追踪。"""
    # 加载章节数据
    async with AsyncSessionLocal() as db:
        chapter = await db.get(Chapter, chapter_id)
        if not chapter:
            yield sse_mod.evt_error("章节不存在")
            return
        volume = await db.get(Volume, chapter.volume_id)
        outline = await db.get(Outline, volume.outline_id) if volume else None
        co = await db.get(ChapterOutline, chapter.chapter_outline_id) if chapter.chapter_outline_id else None
        project_id = volume.project_id if volume else None

        # 上一章结尾
        prev_tail = ""
        if chapter.chapter_no > 1:
            res = await db.execute(
                select(Chapter)
                .where(Chapter.volume_id == chapter.volume_id, Chapter.chapter_no == chapter.chapter_no - 1)
            )
            prev_ch = res.scalars().first()
            if prev_ch and prev_ch.content:
                prev_tail = prev_ch.content[-800:]

    await _record_workflow(project_id, chapter_id, "chapter", "M12", "运行中")
    yield sse_mod.evt_node(f"M12_章节扩写(第{chapter.chapter_no}章)", "运行中")

    # 章节状态置生成中
    async with get_write_session() as wdb:
        c = await wdb.get(Chapter, chapter_id)
        if c:
            c.status = "生成中"

    # 智能上下文组装
    snapshot_view = await get_latest_snapshot_view(project_id)
    task_pkg = _assemble_context(co, volume, outline, prev_tail, snapshot_view)

    prompt = CHAPTER_PROMPT.render(
        chapter_goal=_fmt_json(co.goal) if co else "（无章纲，自由发挥）",
        scenes=_fmt_json(co.scenes) if co else "",
        entities=_fmt_json(co.entities) if co else "",
        emotion_curve=_fmt_json(co.emotion_curve) if co else "",
        chapter_hook=co.chapter_hook if co else "",
        five_rules_brief=_fmt_json(outline.five_rules) if outline else "",
        prev_content_tail=prev_tail,
        fact_snapshot=_fmt_snapshot(snapshot_view),
        active_foreshadows=_fmt_active_foreshadows(snapshot_view),
        active_conflicts=_fmt_active_conflicts(snapshot_view),
    )

    # 流式生成
    full_text = ""
    try:
        async for token in gateway.stream("chapter", [{"role": "user", "content": prompt}]):
            full_text += token
            yield sse_mod.evt_delta(token)
    except Exception as e:
        await _record_workflow(project_id, chapter_id, "chapter", "M12", "失败", str(e))
        async with get_write_session() as wdb:
            c = await wdb.get(Chapter, chapter_id)
            if c:
                c.status = "解析失败"
        yield sse_mod.evt_error(f"章节生成失败: {e}")
        return

    # 分离正文与 CHANGES
    content, changes_text = split_content_and_changes(full_text)

    if not changes_text:
        # CHANGES 缺失，章节置解析失败
        async with get_write_session() as wdb:
            c = await wdb.get(Chapter, chapter_id)
            if c:
                c.content = content
                c.word_count = len(content)
                c.status = "解析失败"
                c.gate_result = "未找到 ---CHANGES--- 变更声明段"
        await _record_workflow(project_id, chapter_id, "chapter", "M13", "失败", "缺CHANGES")
        yield sse_mod.evt_error("未找到 ---CHANGES--- 变更声明段，章节已保存但未通过门禁")
        yield sse_mod.evt_done({"chapter_id": chapter_id, "status": "解析失败"})
        return

    # 落库正文（先存，门禁失败也保留）
    async with get_write_session() as wdb:
        c = await wdb.get(Chapter, chapter_id)
        if c:
            c.content = content
            c.word_count = len(content)
            c.status = "门禁中"
        # 保存版本
        ver_no = await _next_version_no(wdb, chapter_id)
        ver = ChapterVersion(
            chapter_id=chapter_id, version_no=ver_no, content=content, source="初稿"
        )
        wdb.add(ver)
        await wdb.flush()
        if c:
            c.current_version_id = ver.id

    # 推送 changes 事件
    from app.ai.structured import parse_changes
    changes = parse_changes(changes_text)
    yield sse_mod.evt_changes(changes)

    # M13 门禁 + M15 状态追踪
    await _record_workflow(project_id, chapter_id, "chapter", "M13", "运行中")
    yield sse_mod.evt_node("M13_门禁(3道)", "运行中")

    result = await apply_changes_for_chapter(project_id, chapter_id, changes_text)
    yield sse_mod.evt_gate_result(result["passed"], result["gates"])

    if result["passed"]:
        await _record_workflow(project_id, chapter_id, "chapter", "M15", "完成")
        # 推送新快照
        async with AsyncSessionLocal() as db:
            snap = await db.get(FactSnapshot, result["snapshot_id"])
            if snap:
                yield sse_mod.evt_snapshot({
                    "snapshot_id": snap.id,
                    "snapshot_no": snap.snapshot_no,
                    "view": snap.to_view_dict(),
                })
        yield sse_mod.evt_node("M15_状态追踪", "完成")
        yield sse_mod.evt_done({
            "chapter_id": chapter_id,
            "status": "已发布",
            "changes_count": result["changes_count"],
            "snapshot_id": result["snapshot_id"],
        })
    else:
        await _record_workflow(project_id, chapter_id, "chapter", "M13", "失败", "门禁未通过")
        yield sse_mod.evt_node("M13_门禁", "失败")
        yield sse_mod.evt_done({
            "chapter_id": chapter_id,
            "status": "门禁失败",
            "changes_count": result["changes_count"],
        })


# ===== 智能上下文选择器 =====
def _assemble_context(co, volume, outline, prev_tail, snapshot_view) -> dict:
    """组装本章任务包（数据中心打包）。"""
    return {
        "chapter_outline": {
            "goal": co.goal if co else {},
            "scenes": co.scenes if co else [],
            "entities": co.entities if co else {},
            "emotion_curve": co.emotion_curve if co else [],
            "chapter_hook": co.chapter_hook if co else "",
        },
        "volume": {"content": volume.content if volume else ""},
        "five_rules": outline.five_rules if outline else {},
        "prev_tail": prev_tail,
        "snapshot": snapshot_view,
    }


def _fmt_snapshot(view: dict) -> str:
    """格式化快照为可读文本（裁剪：只展示非空维度）。"""
    if not view or all(not v for v in view.values()):
        return "（首章，暂无事实快照）"
    lines = []
    dim_names = {
        "char_state": "角色状态", "char_location": "角色位置",
        "char_appearance": "角色外貌", "conflict_progress": "冲突进度",
        "foreshadow_state": "伏笔状态", "item_state": "物品状态",
    }
    for dim, name in dim_names.items():
        data = view.get(dim, {})
        if data:
            lines.append(f"【{name}】{_fmt_json(data)}")
    return "\n".join(lines)


def _fmt_active_foreshadows(view: dict) -> str:
    """未关闭伏笔。"""
    fs = view.get("foreshadow_state", {}) or {}
    active = {k: v for k, v in fs.items()
              if isinstance(v, dict) and v.get("status") in ("planted", "advanced")}
    return _fmt_json(active) if active else ""


def _fmt_active_conflicts(view: dict) -> str:
    """活跃冲突。"""
    cp = view.get("conflict_progress", {}) or {}
    active = {k: v for k, v in cp.items()
              if isinstance(v, dict) and v.get("status") in ("进行中", "未开始")}
    return _fmt_json(active) if active else ""


async def _next_version_no(wdb, chapter_id: int) -> int:
    result = await wdb.execute(
        select(ChapterVersion.version_no)
        .where(ChapterVersion.chapter_id == chapter_id)
        .order_by(ChapterVersion.version_no.desc())
    )
    row = result.first()
    return (row[0] + 1) if row else 1
