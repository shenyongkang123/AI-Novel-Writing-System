"""门禁2：引用校验。

检查 target 引用的实体是否在当前快照/项目实体表中存在。
op=create 时 target 不应已存在。
"""
from __future__ import annotations

from typing import Any

from app.guards.base import GateResult, Violation

# 各变更类型对应的快照维度字段
TYPE_TO_DIM = {
    "char_state": "char_state",
    "char_location": "char_location",
    "char_appearance": "char_appearance",
    "char_relation": "char_state",  # 关系存在角色状态里
    "conflict_progress": "conflict_progress",
    "foreshadow_state": "foreshadow_state",
    "item_state": "item_state",
    # 以下维度 MVP 快照未追踪，引用校验宽松通过（由一致性门禁把关）
    "plot_node": None,
    "location_state": None,
    "faction_state": None,
    "timeline": None,
    "event_memory": None,
}


def check(changes: list[dict], snapshot: dict[str, Any] | None) -> GateResult:
    """引用校验门禁。

    snapshot: 6 维快照视图 dict（char_state/char_location/...）。
    """
    violations: list[Violation] = []
    snap = snapshot or {}

    for i, c in enumerate(changes):
        ctype = c.get("type")
        op = c.get("op")
        target = c.get("target", "")
        idx = f"[{i}] {ctype}/{target}"

        dim = TYPE_TO_DIM.get(ctype)
        if dim is None:
            # MVP 未追踪的维度，跳过引用校验
            continue

        dim_data = snap.get(dim, {}) or {}
        exists = target in dim_data

        if op == "create" and exists:
            violations.append(Violation(
                "reference", "DUP_CREATE",
                f"{idx} create 操作但 target 已存在于快照 {dim}", target=target,
            ))
        elif op in ("update", "delete") and not exists:
            violations.append(Violation(
                "reference", "MISSING_REF",
                f"{idx} {op} 操作但 target 不存在于快照 {dim}", target=target,
            ))

    return GateResult("reference", not violations, violations)
