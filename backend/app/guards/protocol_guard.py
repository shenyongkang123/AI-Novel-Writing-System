"""门禁1：协议解析。

检查 CHANGES 段是否存在、JSON 是否合法、字段是否符合契约、12 类枚举合法。
"""
from __future__ import annotations

import logging

from app.ai.structured import parse_changes
from app.guards.base import GateResult, Violation
from app.models.change_record import CHANGE_TYPES

logger = logging.getLogger("novel.guards.protocol")

VALID_OPS = {"create", "update", "delete"}


def check(raw_changes_text: str) -> GateResult:
    """协议解析门禁。raw_changes_text 为 ---CHANGES--- 之后的文本。"""
    violations: list[Violation] = []

    if not raw_changes_text or not raw_changes_text.strip():
        return GateResult(
            "protocol", False,
            [Violation("protocol", "MISSING_CHANGES", "未找到 ---CHANGES--- 变更声明段")],
        )

    changes = parse_changes(raw_changes_text)
    if not changes:
        return GateResult(
            "protocol", False,
            [Violation("protocol", "INVALID_JSON", "CHANGES 段 JSON 解析失败或为空")],
        )

    for i, c in enumerate(changes):
        idx = f"[{i}]"
        # 必填字段
        if "type" not in c:
            violations.append(Violation("protocol", "MISSING_TYPE", f"{idx} 缺少 type 字段"))
            continue
        if "op" not in c:
            violations.append(Violation("protocol", "MISSING_OP", f"{idx} 缺少 op 字段"))
            continue
        if "target" not in c or not c["target"]:
            violations.append(Violation("protocol", "MISSING_TARGET", f"{idx} 缺少 target 字段"))
            continue
        # 枚举校验
        if c["type"] not in CHANGE_TYPES:
            violations.append(Violation(
                "protocol", "INVALID_TYPE",
                f"{idx} 非法 type: {c['type']}，可选: {CHANGE_TYPES}", target=c.get("target"),
            ))
        if c["op"] not in VALID_OPS:
            violations.append(Violation(
                "protocol", "INVALID_OP",
                f"{idx} 非法 op: {c['op']}，可选: create/update/delete", target=c.get("target"),
            ))

    return GateResult("protocol", not violations, violations)
