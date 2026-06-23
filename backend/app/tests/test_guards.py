"""门禁与快照单测。"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from app.guards import run_all, all_passed, summarize
from app.ai.structured import parse_changes, split_content_and_changes


def test_protocol_guard_pass():
    """协议解析：合法 CHANGES 通过。"""
    changes_text = '''[
      {"type": "char_state", "op": "update", "target": "c1", "before": {"realm": "练气"}, "after": {"realm": "筑基"}},
      {"type": "item_state", "op": "create", "target": "it1", "after": {"name": "天命剑", "owner": "c1"}}
    ]'''
    results = run_all(changes_text, parse_changes(changes_text), {})
    assert results[0].passed, f"协议门禁应通过: {[v.message for v in results[0].violations]}"


def test_protocol_guard_missing_changes():
    """协议解析：缺 CHANGES 段失败。"""
    results = run_all("", [], None)
    assert not results[0].passed
    assert results[0].violations[0].code == "MISSING_CHANGES"


def test_protocol_guard_invalid_type():
    """协议解析：非法 type 失败。"""
    changes_text = '''[{"type": "unknown_type", "op": "update", "target": "c1", "after": {}}]'''
    results = run_all(changes_text, parse_changes(changes_text), {})
    assert not results[0].passed


def test_reference_guard_create_existing():
    """引用校验：create 但 target 已存在 → 失败。"""
    snapshot = {"char_state": {"c1": {"realm": "练气"}}}
    changes_text = '''[{"type": "char_state", "op": "create", "target": "c1", "after": {"realm": "练气"}}]'''
    changes = parse_changes(changes_text)
    results = run_all(changes_text, changes, snapshot)
    ref = results[1]
    assert not ref.passed
    assert any(v.code == "DUP_CREATE" for v in ref.violations)


def test_reference_guard_update_missing():
    """引用校验：update 但 target 不存在 → 失败。"""
    snapshot = {"char_state": {}}
    changes_text = '''[{"type": "char_state", "op": "update", "target": "c1", "before": {"realm": "练气"}, "after": {"realm": "筑基"}}]'''
    changes = parse_changes(changes_text)
    results = run_all(changes_text, changes, snapshot)
    ref = results[1]
    assert not ref.passed
    assert any(v.code == "MISSING_REF" for v in ref.violations)


def test_consistency_foreshadow_regression():
    """一致性校验：伏笔状态回退 resolved → planted 失败。"""
    snapshot = {"foreshadow_state": {"f1": {"status": "resolved"}}}
    changes_text = '''[{"type": "foreshadow_state", "op": "update", "target": "f1", "before": {"status": "resolved"}, "after": {"status": "planted"}}]'''
    changes = parse_changes(changes_text)
    results = run_all(changes_text, changes, snapshot)
    cons = results[2]
    assert not cons.passed
    assert any(v.code == "FORESHADOW_REGRESSION" for v in cons.violations)


def test_consistency_foreshadow_advance_ok():
    """一致性校验：伏笔 planted → advanced 通过。"""
    snapshot = {"foreshadow_state": {"f1": {"status": "planted"}}}
    changes_text = '''[{"type": "foreshadow_state", "op": "update", "target": "f1", "before": {"status": "planted"}, "after": {"status": "advanced"}}]'''
    changes = parse_changes(changes_text)
    results = run_all(changes_text, changes, snapshot)
    assert results[2].passed


def test_split_content_and_changes():
    """正文与 CHANGES 分离。"""
    raw = """这是正文内容。

---CHANGES---
[{"type": "char_state", "op": "update", "target": "c1", "after": {}}]"""
    content, changes_text = split_content_and_changes(raw)
    assert "这是正文内容" in content
    assert "char_state" in changes_text


def test_all_gates_pass():
    """3 道门禁全通过。"""
    snapshot = {"char_state": {"c1": {"realm": "练气", "abilities": ["御剑"]}}}
    changes_text = '''[
      {"type": "char_state", "op": "update", "target": "c1", "before": {"realm": "练气"}, "after": {"realm": "筑基", "key_event": "突破"}},
      {"type": "char_location", "op": "update", "target": "c1", "before": {"location": "宗门"}, "after": {"location": "烈焰谷"}},
      {"type": "item_state", "op": "create", "target": "it1", "after": {"name": "天命剑", "owner": "c1", "status": "active"}}
    ]'''
    # 先把 location 加到快照（c1 当前在宗门）
    snapshot["char_location"] = {"c1": "宗门"}
    changes = parse_changes(changes_text)
    results = run_all(changes_text, changes, snapshot)
    summary = summarize(results)
    assert all_passed(results), f"应全通过: {summary}"


if __name__ == "__main__":
    tests = [v for k, v in globals().items() if k.startswith("test_") and callable(v)]
    passed = 0
    for t in tests:
        try:
            t()
            print(f"  PASS  {t.__name__}")
            passed += 1
        except AssertionError as e:
            print(f"  FAIL  {t.__name__}: {e}")
        except Exception as e:
            print(f"  ERROR {t.__name__}: {type(e).__name__}: {e}")
    print(f"\n{passed}/{len(tests)} 通过")
