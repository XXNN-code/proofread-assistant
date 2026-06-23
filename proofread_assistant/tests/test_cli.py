import pytest
from unittest.mock import patch, MagicMock
from proofread.cli import main, _default_output_path


class TestCLI:
    def test_missing_input_file(self):
        """缺少输入文件时应报错退出"""
        with pytest.raises(SystemExit):
            main(["nonexistent_file_that_does_not_exist.txt"])

    @patch("proofread.cli.proofread_text")
    @patch("proofread.cli.load_config")
    @patch("proofread.cli.classify_diffs")
    @patch("proofread.cli.extract_diffs")
    def test_basic_flow(
        self,
        mock_extract,
        mock_classify,
        mock_config,
        mock_proofread,
        tmp_path,
    ):
        """基本流程：读取 → 校对 → 输出"""
        input_file = tmp_path / "test.txt"
        input_file.write_text("原始文本", encoding="utf-8")
        output_file = tmp_path / "output.txt"

        mock_config.return_value = MagicMock(
            api_key="k", base_url="u", model_name="m", chunk_size=2000
        )
        mock_proofread.return_value = "校对后文本"
        mock_extract.return_value = []
        mock_classify.return_value = []

        main([str(input_file), "-o", str(output_file)])

        assert output_file.exists()
        assert output_file.read_text(encoding="utf-8") == "校对后文本"

    def test_default_output_name(self):
        """默认输出文件名应为 input_proofread.ext"""
        assert _default_output_path("meeting.txt") == "meeting_proofread.txt"
        assert _default_output_path("notes.md") == "notes_proofread.md"
        assert _default_output_path("/path/to/file.txt") == "/path/to/file_proofread.txt"
