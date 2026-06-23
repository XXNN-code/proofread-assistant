import os
import pytest
from proofread.config import Config, load_config


def test_load_config_from_env_vars(monkeypatch, tmp_path):
    """测试从环境变量加载配置"""
    monkeypatch.setenv("OPENAI_API_KEY", "test-key-123")
    monkeypatch.setenv("OPENAI_BASE_URL", "https://api.deepseek.com/v1")
    monkeypatch.setenv("MODEL_NAME", "deepseek-chat")
    monkeypatch.setenv("CHUNK_SIZE", "3000")

    config = load_config(env_file=None)
    assert config.api_key == "test-key-123"
    assert config.base_url == "https://api.deepseek.com/v1"
    assert config.model_name == "deepseek-chat"
    assert config.chunk_size == 3000


def test_load_config_defaults(monkeypatch):
    """测试默认值"""
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.delenv("OPENAI_BASE_URL", raising=False)
    monkeypatch.delenv("MODEL_NAME", raising=False)
    monkeypatch.delenv("CHUNK_SIZE", raising=False)

    config = load_config(env_file=None)
    assert config.base_url == "https://api.openai.com/v1"
    assert config.model_name == "gpt-4o"
    assert config.chunk_size == 2000


def test_load_config_missing_api_key(monkeypatch):
    """缺少 API Key 时应抛出异常"""
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(ValueError, match="OPENAI_API_KEY"):
        load_config(env_file=None)


def test_load_config_from_dotenv_file(tmp_path, monkeypatch):
    """测试从 .env 文件加载"""
    env_file = tmp_path / ".env"
    env_file.write_text(
        'OPENAI_API_KEY=file-key\nMODEL_NAME=qwen-turbo\n',
        encoding="utf-8",
    )
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("MODEL_NAME", raising=False)
    monkeypatch.delenv("OPENAI_BASE_URL", raising=False)
    monkeypatch.delenv("CHUNK_SIZE", raising=False)

    config = load_config(env_file=str(env_file))
    assert config.api_key == "file-key"
    assert config.model_name == "qwen-turbo"
