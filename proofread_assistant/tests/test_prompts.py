import json
from proofread.prompts import SYSTEM_PROMPT, build_user_prompt, build_review_prompt


def test_system_prompt_contains_key_rules():
    """系统提示词应包含核心校对规则"""
    assert "同音词" in SYSTEM_PROMPT
    assert "标点符号" in SYSTEM_PROMPT
    assert "语气词" in SYSTEM_PROMPT
    assert "不做任何改写" in SYSTEM_PROMPT or "不做润色" in SYSTEM_PROMPT


def test_build_user_prompt_without_context():
    """无上下文时，直接包含待校对文本"""
    result = build_user_prompt("这是测试文本")
    assert "这是测试文本" in result
    assert "仅供参考" not in result


def test_build_user_prompt_with_context():
    """有上下文时，应包含上下文和待校对文本"""
    result = build_user_prompt("当前段落", context="上一段的内容")
    assert "上一段的内容" in result
    assert "当前段落" in result
    assert "仅供参考" in result


def test_build_review_prompt():
    """变更分类提示词应包含所有差异"""
    diffs = [
        {"index": 0, "original": "按理", "modified": "案例"},
        {"index": 1, "original": "嗯", "modified": ""},
    ]
    result = build_review_prompt(diffs)
    assert "按理" in result
    assert "案例" in result
    assert "minor" not in result  # minor 在 system prompt 中，不在 user prompt
    assert "index" in result
