"""结构化输出解析：从 LLM 文本中提取 JSON 并用 Pydantic 校验。

策略：
1. 正文 + ---CHANGES--- 分隔协议：正文部分直接流式，CHANGES 部分解析 JSON。
2. JSON 提取：优先 ```json 代码块，其次裸 JSON，再次正则扫描。
3. Pydantic 校验 + 最多 2 次重试（带错误反馈）。
"""
from __future__ import annotations

import json
import logging
import re
from typing import Type, TypeVar

from pydantic import BaseModel, ValidationError

logger = logging.getLogger("novel.ai.structured")

T = TypeVar("T", bound=BaseModel)

CHANGES_SEPARATOR = "---CHANGES---"


def split_content_and_changes(raw: str) -> tuple[str, str]:
    """分离正文与 CHANGES 段。

    返回 (content, changes_json_str)。无 CHANGES 段时 changes_json_str 为 ""。
    """
    idx = raw.find(CHANGES_SEPARATOR)
    if idx == -1:
        return raw.strip(), ""
    content = raw[:idx].strip()
    changes = raw[idx + len(CHANGES_SEPARATOR):].strip()
    return content, changes


def extract_json(text: str) -> str | None:
    """从文本中提取第一个合法 JSON 串（数组或对象）。

    优先 ```json 代码块，其次裸 JSON。
    """
    # 1. ```json ... ``` 代码块
    m = re.search(r"```(?:json)?\s*(.+?)\s*```", text, re.DOTALL)
    if m:
        candidate = m.group(1).strip()
        if _is_valid_json(candidate):
            return candidate

    # 2. 裸 JSON：找最外层 [ ] 或 { }
    for opener, closer in (("[", "]"), ("{", "}")):
        start = text.find(opener)
        if start == -1:
            continue
        # 从末尾找匹配的 closer
        end = text.rfind(closer)
        if end > start:
            candidate = text[start: end + 1]
            if _is_valid_json(candidate):
                return candidate

    # 3. 逐层尝试（处理尾部多余文本）
    for opener, closer in (("[", "]"), ("{", "}")):
        start = text.find(opener)
        if start == -1:
            continue
        depth = 0
        in_str = False
        esc = False
        for i in range(start, len(text)):
            ch = text[i]
            if esc:
                esc = False
                continue
            if ch == "\\":
                esc = True
                continue
            if ch == '"':
                in_str = not in_str
                continue
            if in_str:
                continue
            if ch == opener:
                depth += 1
            elif ch == closer:
                depth -= 1
                if depth == 0:
                    candidate = text[start: i + 1]
                    if _is_valid_json(candidate):
                        return candidate
                    break
    return None


def _is_valid_json(s: str) -> bool:
    try:
        json.loads(s)
        return True
    except Exception:
        return False


def parse_json_to(text: str, model: Type[T]) -> T | None:
    """提取并解析 JSON 为 Pydantic 模型，失败返回 None。"""
    raw = extract_json(text)
    if raw is None:
        return None
    try:
        data = json.loads(raw)
        return model.model_validate(data)
    except (ValidationError, ValueError) as e:
        logger.warning("Pydantic 校验失败: %s", e)
        return None


def parse_changes(changes_text: str) -> list[dict]:
    """解析 CHANGES 段为变更列表（dict）。"""
    if not changes_text:
        return []
    raw = extract_json(changes_text)
    if raw is None:
        return []
    try:
        data = json.loads(raw)
    except ValueError:
        return []
    # 兼容 {"changes": [...]} 与 [...] 两种
    if isinstance(data, dict) and "changes" in data:
        data = data["changes"]
    if not isinstance(data, list):
        return []
    return [c for c in data if isinstance(c, dict)]
