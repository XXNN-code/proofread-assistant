import pytest
from unittest.mock import MagicMock, patch
from proofread.proofreader import proofread_text
from proofread.config import Config


@pytest.fixture
def config():
    return Config(
        api_key="test-key",
        base_url="https://api.test.com/v1",
        model_name="test-model",
        chunk_size=50,
    )


def _mock_completion(content: str):
    """创建模拟的 ChatCompletion 响应"""
    mock_resp = MagicMock()
    mock_resp.choices = [MagicMock()]
    mock_resp.choices[0].message.content = content
    return mock_resp


class TestProofreadText:
    @patch("proofread.proofreader.OpenAI")
    def test_short_text_single_call(self, mock_openai_cls, config):
        """短文本应只调用一次 API"""
        mock_client = MagicMock()
        mock_openai_cls.return_value = mock_client
        mock_client.chat.completions.create.return_value = _mock_completion(
            "校对后的文本"
        )

        result = proofread_text("原始文本", config)
        assert result == "校对后的文本"
        assert mock_client.chat.completions.create.call_count == 1

    @patch("proofread.proofreader.OpenAI")
    def test_long_text_multiple_calls(self, mock_openai_cls, config):
        """长文本应拆分后多次调用"""
        mock_client = MagicMock()
        mock_openai_cls.return_value = mock_client

        mock_client.chat.completions.create.side_effect = [
            _mock_completion("校对段落一"),
            _mock_completion("校对段落二"),
        ]

        # 生成超过 chunk_size(50) 的文本
        text = "第一段落的内容。" * 5 + "\n\n" + "第二段落的内容。" * 5
        result = proofread_text(text, config)

        assert "校对段落一" in result
        assert "校对段落二" in result
        assert mock_client.chat.completions.create.call_count == 2

    @patch("proofread.proofreader.OpenAI")
    def test_uses_correct_model_and_base_url(self, mock_openai_cls, config):
        """应使用配置中的模型和 base_url"""
        mock_client = MagicMock()
        mock_openai_cls.return_value = mock_client
        mock_client.chat.completions.create.return_value = _mock_completion("结果")

        proofread_text("测试", config)

        mock_openai_cls.assert_called_once_with(
            api_key="test-key",
            base_url="https://api.test.com/v1",
        )
        create_call = mock_client.chat.completions.create.call_args
        assert create_call.kwargs["model"] == "test-model"
