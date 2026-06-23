from proofread.splitter import split_text, extract_context


class TestSplitText:
    def test_short_text_no_split(self):
        """短文本不应拆分"""
        text = "这是一段很短的文本。"
        result = split_text(text, max_size=100)
        assert result == [text]

    def test_split_by_double_newline(self):
        """优先按双换行（段落边界）拆分"""
        para1 = "第一段的内容" * 20
        para2 = "第二段的内容" * 20
        text = f"{para1}\n\n{para2}"
        result = split_text(text, max_size=len(para1) + 10)
        assert len(result) == 2
        assert result[0].strip() == para1
        assert result[1].strip() == para2

    def test_split_by_single_newline(self):
        """段落过长时按单换行拆分"""
        lines = [f"这是第{i}行内容，包含一些文字" for i in range(20)]
        text = "\n".join(lines)
        result = split_text(text, max_size=100)
        assert len(result) > 1
        for chunk in result:
            assert len(chunk) <= 100 or "\n" not in chunk

    def test_split_by_sentence(self):
        """行过长时按句号拆分"""
        sentences = "。".join([f"这是第{i}个句子内容" for i in range(20)]) + "。"
        result = split_text(sentences, max_size=80)
        assert len(result) > 1

    def test_hard_cut_fallback(self):
        """无分隔符时按字符数硬切"""
        text = "啊" * 500
        result = split_text(text, max_size=100)
        assert len(result) == 5
        assert all(len(c) == 100 for c in result)

    def test_empty_text(self):
        """空文本返回空列表"""
        assert split_text("", max_size=100) == []

    def test_preserves_content(self):
        """拆分后拼接应还原原文关键内容"""
        text = "段落一的内容。\n\n段落二的内容。\n\n段落三的内容。"
        chunks = split_text(text, max_size=20)
        rejoined = "\n\n".join(chunks)
        assert "段落一" in rejoined
        assert "段落二" in rejoined
        assert "段落三" in rejoined


class TestExtractContext:
    def test_extract_last_sentences(self):
        """提取最后3个句子"""
        text = "第一句话。第二句话。第三句话。第四句话。第五句话。"
        result = extract_context(text, num_sentences=3)
        assert "第三句话" in result
        assert "第四句话" in result
        assert "第五句话" in result
        assert "第一句话" not in result

    def test_short_text_returns_all(self):
        """文本少于3句时返回全部"""
        text = "只有一句话。"
        result = extract_context(text, num_sentences=3)
        assert result == text

    def test_empty_text(self):
        """空文本返回空字符串"""
        assert extract_context("") == ""
