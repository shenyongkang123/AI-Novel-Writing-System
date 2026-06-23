"""门禁聚合：顺序执行 3 道门禁。"""
from __future__ import annotations

from typing import Any

from app.guards.base import GateResult, Violation
from app.guards import consistency_guard, protocol_guard, reference_guard


def run_all(
    raw_changes_text: str,
    changes: list[dict],
    snapshot: dict[str, Any] | None,
) -> list[GateResult]:
    """顺序执行 3 道门禁，返回各门禁结果。

    协议解析 → 引用校验 → 一致性校验。
    前道失败仍继续后续（收集所有违规），但引用/一致性在协议失败时意义有限。
    """
    results: list[GateResult] = []
    # 1. 协议解析
    r1 = protocol_guard.check(raw_changes_text)
    results.append(r1)
    # 2. 引用校验（需 changes 已解析）
    r2 = reference_guard.check(changes, snapshot)
    results.append(r2)
    # 3. 一致性校验
    r3 = consistency_guard.check(changes, snapshot)
    results.append(r3)
    return results


def all_passed(results: list[GateResult]) -> bool:
    return all(r.passed for r in results)


def summarize(results: list[GateResult]) -> dict:
    return {
        "passed": all_passed(results),
        "gates": [r.to_dict() for r in results],
    }
