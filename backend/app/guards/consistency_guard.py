"""门禁3：一致性校验。

规则引擎纯函数：(prev_snapshot, change) -> Violation|None
规则：
- 伏笔单向流转：planted → advanced → resolved，不可逆
- 物品守恒：item owner 变更需双方在场（before.owner 存在）
- 能力守恒：char_state 能力新增需有来源（after 标注来源，否则警告）
- 位置连续性：char_location 变更需 before 与 after 均存在（首次出现除外）
"""
from __future__ import annotations

from typing import Any

from app.guards.base import GateResult, Violation

# 伏笔状态流转顺序
FORESHADOW_ORDER = {"planted": 0, "advanced": 1, "resolved": 2}


def check(changes: list[dict], snapshot: dict[str, Any] | None) -> GateResult:
    """一致性校验门禁。"""
    violations: list[Violation] = []
    snap = snapshot or {}

    for i, c in enumerate(changes):
        ctype = c.get("type")
        op = c.get("op")
        target = c.get("target", "")
        before = c.get("before") or {}
        after = c.get("after") or {}
        idx = f"[{i}] {ctype}/{target}"

        if ctype == "foreshadow_state":
            _check_foreshadow(idx, target, op, before, after, snap, violations)
        elif ctype == "item_state":
            _check_item(idx, target, op, before, after, snap, violations)
        elif ctype == "char_state":
            _check_char_ability(idx, target, op, before, after, violations)
        elif ctype == "char_location":
            _check_location(idx, target, op, before, after, snap, violations)

    return GateResult("consistency", not violations, violations)


def _check_foreshadow(idx, target, op, before, after, snap, violations):
    """伏笔单向流转。"""
    prev_state = (before.get("status") or "").lower()
    new_state = (after.get("status") or "").lower()
    if not new_state or new_state not in FORESHADOW_ORDER:
        return
    # 查快照当前状态
    fs_snap = snap.get("foreshadow_state", {}) or {}
    cur = fs_snap.get(target, {})
    cur_state = (cur.get("status") or "").lower() if isinstance(cur, dict) else ""
    base_state = prev_state or cur_state
    if base_state and base_state in FORESHADOW_ORDER:
        if FORESHADOW_ORDER[new_state] < FORESHADOW_ORDER[base_state]:
            violations.append(Violation(
                "consistency", "FORESHADOW_REGRESSION",
                f"{idx} 伏笔状态非法回退: {base_state} → {new_state}（只能单调推进）",
                target=target,
            ))


def _check_item(idx, target, op, before, after, snap, violations):
    """物品守恒：owner 变更需 before.owner 存在（非 create）。"""
    if op != "update":
        return
    prev_owner = before.get("owner")
    new_owner = after.get("owner")
    if prev_owner and new_owner and prev_owner != new_owner:
        # 物品从一人转到另一人，prev_owner 应存在
        item_snap = snap.get("item_state", {}) or {}
        cur = item_snap.get(target, {})
        cur_owner = cur.get("owner") if isinstance(cur, dict) else None
        if cur_owner and cur_owner != prev_owner:
            violations.append(Violation(
                "consistency", "ITEM_OWNER_MISMATCH",
                f"{idx} 物品 owner 变更 before.owner={prev_owner} 与快照当前 owner={cur_owner} 不符",
                target=target,
            ))


def _check_char_ability(idx, target, op, before, after, violations):
    """能力守恒：新增能力需标注来源（key_event 或 source），否则警告级。"""
    if op != "update":
        return
    prev_abilities = (before.get("abilities") or [])
    new_abilities = (after.get("abilities") or [])
    if isinstance(prev_abilities, list) and isinstance(new_abilities, list):
        added = [a for a in new_abilities if a not in prev_abilities]
        if added and not after.get("key_event") and not after.get("source"):
            # 警告级：记为违规但不一定阻断（视策略）
            violations.append(Violation(
                "consistency", "ABILITY_NO_SOURCE",
                f"{idx} 新增能力 {added} 未标注来源（key_event/source）",
                target=target,
            ))


def _check_location(idx, target, op, before, after, snap, violations):
    """位置连续性：update 时 before.location 应与快照一致。"""
    if op != "update":
        return
    loc_snap = snap.get("char_location", {}) or {}
    cur = loc_snap.get(target)
    cur_loc = cur if isinstance(cur, str) else (cur.get("location") if isinstance(cur, dict) else None)
    prev_loc = before.get("location")
    if cur_loc and prev_loc and cur_loc != prev_loc:
        violations.append(Violation(
            "consistency", "LOCATION_MISMATCH",
            f"{idx} 位置变更 before.location={prev_loc} 与快照当前位置={cur_loc} 不符",
            target=target,
        ))
