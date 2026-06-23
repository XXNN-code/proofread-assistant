"""Prompt 模板管理"""

import json

SYSTEM_PROMPT = """\
你是一个中文语音转文字的校对助手。你的任务是修正以下语音识别产生的文本错误。

校对规则：
1. 修正同音词/近音词错误（如"按理"→"案例"、"部属"→"部署"）
2. 修正标点符号错误（补充缺失的标点、修正错误的标点）
3. 删除多余的语气词和口头禅（如"嗯"、"啊"、"然后就是说"、"对对对"等）
4. 保持原文的意思和语气完全不变，不做任何改写或润色
5. 保持原文的段落结构

只输出校对后的文本，不要添加任何解释说明。"""

REVIEW_SYSTEM_PROMPT = """\
你是一个文本校对变更分类助手。请对每一处修改判断属于哪一类：
- "minor"：语气词删除、标点符号修正等无关紧要的修改
- "significant"：同音词替换、措辞修正等实质性修改

请以 JSON 数组格式输出，每项包含 index（差异编号）和 type（"minor" 或 "significant"），不要任何解释。
示例：[{"index": 0, "type": "minor"}, {"index": 1, "type": "significant"}]"""


def build_user_prompt(chunk: str, context: str | None = None) -> str:
    """构建校对用户消息。

    Args:
        chunk: 待校对的文本段落
        context: 上一段末尾的上下文（可选）

    Returns:
        格式化后的用户消息
    """
    if context:
        return (
            f"[上一段末尾（仅供参考，不要输出这部分）]：\n{context}\n\n"
            f"[请校对以下文本]：\n{chunk}"
        )
    return f"[请校对以下文本]：\n{chunk}"


def build_review_prompt(diffs: list[dict]) -> str:
    """构建变更分类提示词。

    Args:
        diffs: 差异列表，每项包含 index、original、modified

    Returns:
        格式化后的分类提示词
    """
    diffs_json = json.dumps(diffs, ensure_ascii=False, indent=2)
    return f"差异列表：\n{diffs_json}"
