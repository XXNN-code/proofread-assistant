"""配置管理模块 — 从 .env 文件和环境变量加载配置"""

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Config:
    """应用配置"""
    api_key: str
    base_url: str
    model_name: str
    chunk_size: int


def load_config(env_file: str | None = ".env") -> Config:
    """加载配置。优先级：环境变量 > .env 文件 > 默认值。

    Args:
        env_file: .env 文件路径。传 None 则不读取文件。

    Returns:
        Config 实例

    Raises:
        ValueError: 缺少必填的 OPENAI_API_KEY
    """
    if env_file is not None:
        load_dotenv(env_file, override=False)

    api_key = os.environ.get("OPENAI_API_KEY", "")
    if not api_key:
        raise ValueError(
            "缺少 OPENAI_API_KEY。请在 .env 文件中设置，或通过环境变量传入。"
        )

    return Config(
        api_key=api_key,
        base_url=os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"),
        model_name=os.environ.get("MODEL_NAME", "gpt-4o"),
        chunk_size=int(os.environ.get("CHUNK_SIZE", "2000")),
    )
