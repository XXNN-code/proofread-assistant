"""变更审核模块

对比校对前后文本，提取差异并批量发送给 LLM 分类。
"""

import difflib
import json
import re
import sys
from dataclasses import dataclass

from openai import OpenAI

from .config import Config
from .prompts import REVIEW_SYSTEM_PROMPT, build_review_prompt


@dataclass
class Diff:
    """一处文本差异"""
    index: int
    original: str
    modified: str
    line_num: int


def extract_diffs(original: str, modified: str) -> list[Diff]:
    """提取两段文本之间的所有差异。

    Args:
        original: 校对前的文本
        modified: 校对后的文本

    Returns:
        差异列表
    """
    orig_lines = original.splitlines(keepends=True)
    mod_lines = modified.splitlines(keepends=True)

    matcher = difflib.SequenceMatcher(None, orig_lines, mod_lines)
    diffs: list[Diff] = []
    diff_index = 0

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue

        orig_text = "".join(orig_lines[i1:i2]).strip()
        mod_text = "".join(mod_lines[j1:j2]).strip()

        diffs.append(Diff(
            index=diff_index,
            original=orig_text,
            modified=mod_text,
            line_num=i1 + 1,  # 1-indexed
        ))
        diff_index += 1

    return diffs


def classify_diffs(
    diffs: list[Diff], config: Config
) -> list[tuple[Diff, str]]:
    """批量将差异发送给 LLM 分类。

    Args:
        diffs: 差异列表
        config: 应用配置

    Returns:
        (Diff, 类型) 的列表，类型为 "minor" 或 "significant"
    """
    if not diffs:
        return []

    client = OpenAI(api_key=config.api_key, base_url=config.base_url)

    diffs_for_prompt = [
        {"index": d.index, "original": d.original, "modified": d.modified}
        for d in diffs
    ]
    user_prompt = build_review_prompt(diffs_for_prompt)

    response = client.chat.completions.create(
        model=config.model_name,
        messages=[
            {"role": "system", "content": REVIEW_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0,
    )

    raw = response.choices[0].message.content.strip()

    # 解析 JSON 响应
    try:
        classifications = json.loads(raw)
    except json.JSONDecodeError:
        # 如果 LLM 返回的不是纯 JSON，尝试提取 JSON 部分
        json_match = re.search(r"\[.*\]", raw, re.DOTALL)
        if json_match:
            classifications = json.loads(json_match.group())
        else:
            # 兜底：全部标记为 significant
            return [(d, "significant") for d in diffs]

    # 构建 index -> type 映射
    type_map = {item["index"]: item["type"] for item in classifications}

    return [
        (d, type_map.get(d.index, "significant"))
        for d in diffs
    ]


def print_review_report(
    classified: list[tuple[Diff, str]], num_chunks: int
) -> None:
    """在终端打印变更审核报告。

    Args:
        classified: 分类后的 (Diff, 类型) 列表
        num_chunks: 处理的段落数
    """
    significant = [(d, t) for d, t in classified if t == "significant"]
    minor = [(d, t) for d, t in classified if t == "minor"]

    print(f"\n📝 校对完成！共处理 {num_chunks} 段文本。\n", file=sys.stderr)

    if significant:
        print(
            f"⚠️  以下 {len(significant)} 处实质性修改请确认：\n",
            file=sys.stderr,
        )
        for diff, _ in significant:
            orig = diff.original if diff.original else "(空)"
            mod = diff.modified if diff.modified else "(删除)"
            print(
                f'  第 {diff.line_num} 行: "{orig}" → "{mod}"',
                file=sys.stderr,
            )
        print(file=sys.stderr)

    if minor:
        print(
            f"✅ 另有 {len(minor)} 处语气词/标点修正已自动处理。\n",
            file=sys.stderr,
        )

    if not significant and not minor:
        print("✅ 未发现任何修改。\n", file=sys.stderr)
