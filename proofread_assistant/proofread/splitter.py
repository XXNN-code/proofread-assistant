"""文本智能拆分模块

按自然边界（段落 > 换行 > 句号）拆分长文本，保证每段不超过指定字符数。
"""

import re


def split_text(text: str, max_size: int = 2000) -> list[str]:
    """按自然边界拆分文本。

    拆分优先级：双换行 > 单换行 > 句号/问号/感叹号 > 硬切割

    Args:
        text: 原始文本
        max_size: 每段最大字符数

    Returns:
        拆分后的文本段落列表
    """
    if not text.strip():
        return []

    if len(text) <= max_size:
        return [text]

    # 第一级：按双换行拆分
    chunks = _split_and_merge(text, "\n\n", max_size)

    # 第二级：对仍然超限的段落按单换行拆分
    chunks = _refine_chunks(chunks, "\n", max_size)

    # 第三级：对仍然超限的段落按句子拆分
    chunks = _refine_chunks_by_sentence(chunks, max_size)

    # 第四级：硬切割兜底
    chunks = _hard_cut(chunks, max_size)

    return chunks


def _split_and_merge(text: str, separator: str, max_size: int) -> list[str]:
    """按分隔符拆分，然后贪心合并不超过 max_size 的相邻段。"""
    parts = text.split(separator)
    chunks: list[str] = []
    current = ""

    for part in parts:
        candidate = f"{current}{separator}{part}" if current else part
        if len(candidate) <= max_size:
            current = candidate
        else:
            if current:
                chunks.append(current)
            current = part

    if current:
        chunks.append(current)

    return chunks


def _refine_chunks(chunks: list[str], separator: str, max_size: int) -> list[str]:
    """对超限的段落用更细的分隔符再拆分。"""
    result: list[str] = []
    for chunk in chunks:
        if len(chunk) <= max_size:
            result.append(chunk)
        else:
            result.extend(_split_and_merge(chunk, separator, max_size))
    return result


def _refine_chunks_by_sentence(chunks: list[str], max_size: int) -> list[str]:
    """按中文句末标点拆分超限段落。"""
    sentence_pattern = re.compile(r"(?<=[。？！])")
    result: list[str] = []

    for chunk in chunks:
        if len(chunk) <= max_size:
            result.append(chunk)
            continue

        sentences = sentence_pattern.split(chunk)
        sentences = [s for s in sentences if s]  # 过滤空字符串

        current = ""
        for sentence in sentences:
            candidate = current + sentence
            if len(candidate) <= max_size:
                current = candidate
            else:
                if current:
                    result.append(current)
                current = sentence

        if current:
            result.append(current)

    return result


def _hard_cut(chunks: list[str], max_size: int) -> list[str]:
    """对仍然超限的段落按字符数硬切割（兜底）。"""
    result: list[str] = []
    for chunk in chunks:
        if len(chunk) <= max_size:
            result.append(chunk)
        else:
            for i in range(0, len(chunk), max_size):
                result.append(chunk[i : i + max_size])
    return result


def extract_context(chunk: str, num_sentences: int = 3) -> str:
    """从段落末尾提取指定数量的句子作为上下文。

    Args:
        chunk: 文本段落
        num_sentences: 要提取的句子数量

    Returns:
        末尾句子组成的字符串
    """
    if not chunk:
        return ""

    # 按句末标点拆分
    sentences = re.split(r"(?<=[。？！])", chunk)
    sentences = [s for s in sentences if s.strip()]

    if len(sentences) <= num_sentences:
        return chunk

    return "".join(sentences[-num_sentences:])
