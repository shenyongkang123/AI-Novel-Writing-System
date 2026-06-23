"""SSE 事件封装。"""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any


@dataclass
class SSEEvent:
    """一个 SSE 事件。"""

    type: str
    data: Any = None

    def encode(self) -> str:
        payload = self.data
        if not isinstance(payload, str):
            payload = json.dumps(payload, ensure_ascii=False, default=str)
        return f"event: {self.type}\ndata: {payload}\n\n"


def sse(event_type: str, data: Any = None) -> str:
    """快捷构造 SSE 帧字符串。"""
    return SSEEvent(event_type, data).encode()


# 常用事件快捷函数
def evt_delta(token: str) -> str:
    return sse("delta", {"token": token})


def evt_changes(changes: list[dict]) -> str:
    return sse("changes", {"changes": changes})


def evt_gate_result(passed: bool, detail: Any = None) -> str:
    return sse("gate_result", {"passed": passed, "detail": detail})


def evt_snapshot(snapshot: dict) -> str:
    return sse("snapshot", snapshot)


def evt_node(node: str, status: str, extra: Any = None) -> str:
    payload = {"node": node, "status": status}
    if extra:
        payload["extra"] = extra
    return sse("node", payload)


def evt_error(message: str, code: str = "error") -> str:
    return sse("error", {"message": message, "code": code})


def evt_done(summary: Any = None) -> str:
    return sse("done", summary or {})
