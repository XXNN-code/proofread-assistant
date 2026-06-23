"""CLI 入口模块"""

import argparse
import os
import sys

from .config import load_config
from .proofreader import proofread_text
from .reviewer import classify_diffs, extract_diffs, print_review_report


def _default_output_path(input_path: str) -> str:
    """根据输入路径生成默认输出路径。

    Args:
        input_path: 输入文件路径

    Returns:
        输出文件路径（在文件名后加 _proofread）
    """
    root, ext = os.path.splitext(input_path)
    return f"{root}_proofread{ext}"


def main(argv: list[str] | None = None) -> None:
    """CLI 主函数。

    Args:
        argv: 命令行参数列表（默认使用 sys.argv）
    """
    parser = argparse.ArgumentParser(
        prog="proofread",
        description="语音转文字校对工具 — 通过 LLM 自动校对语音识别文本",
    )
    parser.add_argument(
        "input_file",
        help="输入文件路径 (.txt 或 .md)",
    )
    parser.add_argument(
        "-o", "--output",
        help="输出文件路径（默认: 输入文件名_proofread.ext）",
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        help="每段最大字符数（覆盖 .env 配置）",
    )
    parser.add_argument(
        "--env-file",
        default=".env",
        help=".env 配置文件路径（默认: .env）",
    )

    args = parser.parse_args(argv)

    # 验证输入文件
    if not os.path.isfile(args.input_file):
        print(f"❌ 文件不存在: {args.input_file}", file=sys.stderr)
        sys.exit(1)

    # 加载配置
    try:
        config = load_config(env_file=args.env_file)
    except ValueError as e:
        print(f"❌ 配置错误: {e}", file=sys.stderr)
        sys.exit(1)

    # 命令行参数覆盖配置
    if args.chunk_size:
        from .config import Config
        config = Config(
            api_key=config.api_key,
            base_url=config.base_url,
            model_name=config.model_name,
            chunk_size=args.chunk_size,
        )

    # 确定输出路径
    output_path = args.output or _default_output_path(args.input_file)

    # 读取输入文件
    with open(args.input_file, "r", encoding="utf-8") as f:
        original_text = f.read()

    if not original_text.strip():
        print("⚠️ 输入文件为空", file=sys.stderr)
        sys.exit(0)

    print(f"📖 读取文件: {args.input_file}", file=sys.stderr)
    print(f"🤖 模型: {config.model_name}", file=sys.stderr)
    print(f"📐 每段最大字符数: {config.chunk_size}", file=sys.stderr)
    print(file=sys.stderr)

    # 校对
    proofed_text = proofread_text(original_text, config)

    # 变更审核
    diffs = extract_diffs(original_text, proofed_text)
    if diffs:
        print("🔍 正在分析变更...", file=sys.stderr)
        classified = classify_diffs(diffs, config)
        from .splitter import split_text
        num_chunks = len(split_text(original_text, config.chunk_size))
        print_review_report(classified, num_chunks)
    else:
        print("\n✅ 未发现任何需要修改的地方。\n", file=sys.stderr)

    # 保存输出
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(proofed_text)

    print(f"💾 校对结果已保存到: {output_path}", file=sys.stderr)


if __name__ == "__main__":
    main()
