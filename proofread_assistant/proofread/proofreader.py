"""LLM 校对核心逻辑

调用 OpenAI 兼容 API 对文本进行逐段校对。
"""

import sys
import time

from openai import OpenAI

from .config import Config
from .prompts import SYSTEM_PROMPT, build_user_prompt
from .splitter import extract_context, split_text


def proofread_text(text: str, config: Config) -> str:
    """校对文本。长文本自动拆分后逐段处理。

    Args:
        text: 待校对的原始文本
        config: 应用配置

    Returns:
        校对后的完整文本
    """
    client = OpenAI(api_key=config.api_key, base_url=config.base_url)

    chunks = split_text(text, max_size=config.chunk_size)
    if not chunks:
        return ""

    total = len(chunks)
    results: list[str] = []
    prev_context: str | None = None

    for i, chunk in enumerate(chunks):
        if total > 1:
            print(f"  [{i + 1}/{total}] 正在校对...", file=sys.stderr)

        proofed = _call_llm(client, config.model_name, chunk, prev_context)
        results.append(proofed)

        # 提取当前段末尾作为下一段的上下文
        prev_context = extract_context(chunk)

    return "\n\n".join(results)


def _call_llm(
    client: OpenAI,
    model: str,
    chunk: str,
    context: str | None,
    max_retries: int = 3,
) -> str:
    """调用 LLM 校对单段文本，带重试机制。

    Args:
        client: OpenAI 客户端
        model: 模型名称
        chunk: 待校对的文本段落
        context: 上一段末尾上下文
        max_retries: 最大重试次数

    Returns:
        校对后的文本
    """
    user_prompt = build_user_prompt(chunk, context)

    for attempt in range(max_retries):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.3,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            if attempt < max_retries - 1:
                wait = 2 ** attempt
                print(
                    f"  ⚠️ API 调用失败，{wait}s 后重试: {e}",
                    file=sys.stderr,
                )
                time.sleep(wait)
            else:
                raise RuntimeError(f"API 调用失败（已重试 {max_retries} 次）: {e}") from e
