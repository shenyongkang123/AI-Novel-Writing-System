"""门禁基类与结果。"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Violation:
    """一条门禁违规。"""

    gate: str
    code: str
    message: str
    target: str | None = None
    detail: Any = None


@dataclass
class GateResult:
    """门禁结果。"""

    gate: str
    passed: bool
    violations: list[Violation] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "gate": self.gate,
            "passed": self.passed,
            "violations": [
                {"gate": v.gate, "code": v.code, "message": v.message, "target": v.target}
                for v in self.violations
            ],
        }
