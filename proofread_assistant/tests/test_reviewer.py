import json
import pytest
from unittest.mock import MagicMock, patch
from proofread.reviewer import Diff, extract_diffs, classify_diffs
from proofread.config import Config


@pytest.fixture
def config():
    return Config(
        api_key="test-key",
        base_url="https://api.test.com/v1",
        model_name="test-model",
        chunk_size=2000,
    )


class TestExtractDiffs:
    def test_identical_texts(self):
        """相同文本应无差异"""
        assert extract_diffs("hello", "hello") == []

    def test_simple_replacement(self):
        """简单替换应被检测到"""
        diffs = extract_diffs(
            "我们需要考虑这个按理",
            "我们需要考虑这个案例",
        )
        assert len(diffs) >= 1
        # 检查差异内容包含了关键变化
        all_originals = " ".join(d.original for d in diffs)
        all_modifieds = " ".join(d.modified for d in diffs)
        assert "按理" in all_originals
        assert "案例" in all_modifieds

    def test_deletion(self):
        """删除内容应被检测到"""
        diffs = extract_diffs(
            "嗯然后我们需要处理",
            "我们需要处理",
        )
        assert len(diffs) >= 1

    def test_multiline_diffs(self):
        """多行文本差异应记录行号"""
        original = "第一行\n第二行按理\n第三行"
        modified = "第一行\n第二行案例\n第三行"
        diffs = extract_diffs(original, modified)
        assert len(diffs) >= 1
        assert any(d.line_num == 2 for d in diffs)


class TestClassifyDiffs:
    @patch("proofread.reviewer.OpenAI")
    def test_batch_classification(self, mock_openai_cls, config):
        """应批量分类所有差异"""
        mock_client = MagicMock()
        mock_openai_cls.return_value = mock_client

        mock_resp = MagicMock()
        mock_resp.choices = [MagicMock()]
        mock_resp.choices[0].message.content = json.dumps([
            {"index": 0, "type": "significant"},
            {"index": 1, "type": "minor"},
        ])
        mock_client.chat.completions.create.return_value = mock_resp

        diffs = [
            Diff(index=0, original="按理", modified="案例", line_num=1),
            Diff(index=1, original="嗯", modified="", line_num=2),
        ]

        result = classify_diffs(diffs, config)

        # 只调用一次 API
        assert mock_client.chat.completions.create.call_count == 1
        assert len(result) == 2
        assert result[0] == (diffs[0], "significant")
        assert result[1] == (diffs[1], "minor")

    def test_empty_diffs(self, config):
        """空差异列表无需 API 调用"""
        result = classify_diffs([], config)
        assert result == []
