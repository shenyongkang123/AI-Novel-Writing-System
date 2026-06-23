"""快照服务：变更声明的幂等应用与快照生成。

流程：
1. 解析 CHANGES → 写入未应用的 ChangeRecord
2. 跑 3 道门禁
3. 通过后按 type 分组，对快照各维度 deep-merge（after 覆盖 target）
4. 生成新 FactSnapshot（拷贝上一章 + 应用），chapter_id 指向当前章
5. 全部 applied=true，章节状态 done

幂等键 (chapter_id, change_type, target, op) 唯一约束。
"""
from __future__ import annotations

import logging
from typing import Any

from sqlalchemy import select

from app.core.database import get_write_session, AsyncSessionLocal
from app.guards import run_all, summarize, all_passed
from app.ai.structured import parse_changes
from app.models import ChangeRecord, Chapter, FactSnapshot

logger = logging.getLogger("novel.services.snapshot")


async def get_latest_snapshot_view(project_id: int) -> dict[str, Any]:
    """获取项目最新快照的 6 维视图 dict。无快照返回空 dict。"""
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(FactSnapshot)
            .where(FactSnapshot.project_id == project_id)
            .order_by(FactSnapshot.snapshot_no.desc())
        )
        snap = result.scalars().first()
        if not snap:
            return _empty_snapshot()
        return snap.to_view_dict()


async def get_latest_snapshot_id(project_id: int) -> int | None:
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(FactSnapshot.id, FactSnapshot.snapshot_no)
            .where(FactSnapshot.project_id == project_id)
            .order_by(FactSnapshot.snapshot_no.desc())
        )
        row = result.first()
        return row[0] if row else None


async def apply_changes_for_chapter(
    project_id: int,
    chapter_id: int,
    raw_changes_text: str,
) -> dict:
    """对章节应用变更声明：门禁 + 落库 + 生成新快照。

    返回 {"passed": bool, "gates": [...], "snapshot_id": int|None, "changes_count": int}
    """
    changes = parse_changes(raw_changes_text)

    # 获取当前快照视图
    snapshot_view = await get_latest_snapshot_view(project_id)

    # 跑门禁
    results = run_all(raw_changes_text, changes, snapshot_view)
    summary = summarize(results)

    if not all_passed(results):
        # 门禁失败：记录拒绝的变更，章节置 gate_failed
        await _persist_rejected(project_id, chapter_id, changes, summary)
        async with get_write_session() as wdb:
            ch = await wdb.get(Chapter, chapter_id)
            if ch:
                ch.status = "门禁失败"
                ch.gate_result = _format_gate_result(summary)
        return {
            "passed": False,
            "gates": summary["gates"],
            "snapshot_id": None,
            "changes_count": len(changes),
        }

    # 门禁通过：落库变更记录 + 生成新快照
    async with get_write_session() as wdb:
        # 写 ChangeRecord（幂等：唯一约束兜底）
        applied_records = []
        for c in changes:
            cr = ChangeRecord(
                project_id=project_id,
                chapter_id=chapter_id,
                change_type=c["type"],
                op=c["op"],
                target=c["target"],
                before=c.get("before") or {},
                after=c.get("after") or {},
                applied=False,
            )
            wdb.add(cr)
            applied_records.append(cr)
        await wdb.flush()

        # 生成新快照：deep-merge 到上一快照
        new_snap = await _build_new_snapshot(wdb, project_id, chapter_id, changes, snapshot_view)
        # 标记变更已应用
        for cr in applied_records:
            cr.applied = True
            cr.applied_snapshot_id = new_snap.id

        # 章节状态
        ch = await wdb.get(Chapter, chapter_id)
        if ch:
            ch.status = "已发布"
            ch.gate_result = "门禁通过"

    return {
        "passed": True,
        "gates": summary["gates"],
        "snapshot_id": new_snap.id,
        "changes_count": len(changes),
    }


async def _build_new_snapshot(
    wdb,
    project_id: int,
    chapter_id: int,
    changes: list[dict],
    prev_view: dict[str, Any],
) -> FactSnapshot:
    """deep-merge 变更到上一快照视图，生成新 FactSnapshot。"""
    # 拷贝上一快照（深拷贝）
    new_view = {
        "char_state": _deep_copy(prev_view.get("char_state", {})),
        "char_location": _deep_copy(prev_view.get("char_location", {})),
        "char_appearance": _deep_copy(prev_view.get("char_appearance", {})),
        "conflict_progress": _deep_copy(prev_view.get("conflict_progress", {})),
        "foreshadow_state": _deep_copy(prev_view.get("foreshadow_state", {})),
        "item_state": _deep_copy(prev_view.get("item_state", {})),
    }

    # 应用变更
    for c in changes:
        ctype = c["type"]
        op = c["op"]
        target = c["target"]
        after = c.get("after") or {}
        before = c.get("before") or {}

        if ctype == "char_state":
            _apply_dim(new_view["char_state"], target, op, before, after)
        elif ctype == "char_location":
            _apply_dim(new_view["char_location"], target, op, before, after)
        elif ctype == "char_appearance":
            _apply_dim(new_view["char_appearance"], target, op, before, after)
        elif ctype in ("char_relation",):
            # 关系存在 char_state[target] 里
            _apply_relation(new_view["char_state"], target, op, before, after)
        elif ctype == "conflict_progress":
            _apply_dim(new_view["conflict_progress"], target, op, before, after)
        elif ctype == "foreshadow_state":
            _apply_dim(new_view["foreshadow_state"], target, op, before, after)
        elif ctype == "item_state":
            _apply_dim(new_view["item_state"], target, op, before, after)
        # 其余维度 MVP 快照不追踪，忽略

    # 计算 snapshot_no
    prev_id = await get_latest_snapshot_id(project_id)
    result = await wdb.execute(
        select(FactSnapshot.snapshot_no)
        .where(FactSnapshot.project_id == project_id)
        .order_by(FactSnapshot.snapshot_no.desc())
    )
    row = result.first()
    snap_no = (row[0] + 1) if row else 1

    new_snap = FactSnapshot(
        project_id=project_id,
        chapter_id=chapter_id,
        snapshot_no=snap_no,
        prev_snapshot_id=prev_id,
        char_state=new_view["char_state"],
        char_location=new_view["char_location"],
        char_appearance=new_view["char_appearance"],
        conflict_progress=new_view["conflict_progress"],
        foreshadow_state=new_view["foreshadow_state"],
        item_state=new_view["item_state"],
    )
    wdb.add(new_snap)
    await wdb.flush()
    return new_snap


def _apply_dim(dim_dict: dict, target: str, op: str, before: dict, after: dict) -> None:
    """对单个维度 dict 应用变更。"""
    if op == "delete":
        dim_dict.pop(target, None)
    elif op == "create":
        dim_dict[target] = after
    elif op == "update":
        cur = dim_dict.get(target, {})
        if isinstance(cur, dict):
            cur.update(after)
            dim_dict[target] = cur
        else:
            dim_dict[target] = after


def _apply_relation(char_state: dict, target: str, op: str, before: dict, after: dict) -> None:
    """关系变更应用到 char_state[target].relationships。"""
    cur = char_state.get(target, {})
    if not isinstance(cur, dict):
        cur = {}
    rels = cur.get("relationships", {})
    if isinstance(rels, list):
        rels = {}
    if op == "delete":
        rels.pop(after.get("target_id", ""), None)
    else:
        rels[after.get("target_id", str(len(rels)))] = after
    cur["relationships"] = rels
    char_state[target] = cur


def _deep_copy(obj):
    import copy
    return copy.deepcopy(obj)


def _empty_snapshot() -> dict[str, Any]:
    return {
        "char_state": {},
        "char_location": {},
        "char_appearance": {},
        "conflict_progress": {},
        "foreshadow_state": {},
        "item_state": {},
    }


async def _persist_rejected(
    project_id: int, chapter_id: int, changes: list[dict], summary: dict
) -> None:
    """门禁失败时记录被拒绝的变更。"""
    try:
        async with get_write_session() as wdb:
            for c in changes:
                cr = ChangeRecord(
                    project_id=project_id,
                    chapter_id=chapter_id,
                    change_type=c.get("type", "event_memory"),
                    op=c.get("op", "update"),
                    target=c.get("target", ""),
                    before=c.get("before") or {},
                    after=c.get("after") or {},
                    applied=False,
                    rejected=True,
                    reject_reason=_format_gate_result(summary),
                )
                wdb.add(cr)
    except Exception as e:
        logger.warning("记录拒绝变更失败: %s", e)


def _format_gate_result(summary: dict) -> str:
    """格式化门禁结果为简短字符串。"""
    lines = []
    for g in summary.get("gates", []):
        if not g["passed"]:
            vs = "; ".join(v["message"] for v in g["violations"])
            lines.append(f"[{g['gate']}] {vs}")
    return " | ".join(lines) if lines else "通过"
