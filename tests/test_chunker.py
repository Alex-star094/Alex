"""文本分块模块测试"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_chunk_text_basic():
    """测试基本分块"""
    from chunker import chunk_text

    # 生成足够长的文本以触发分块
    text = "这是第一句话。这是第二句话。这是第三句话。" * 20
    chunks = chunk_text(text, source="test.txt")

    assert len(chunks) >= 1
    for chunk in chunks:
        assert "text" in chunk
        assert "source" in chunk
        assert "index" in chunk
        assert chunk["source"] == "test.txt"
        assert isinstance(chunk["index"], int)
        assert len(chunk["text"]) > 0


def test_chunk_text_short():
    """测试短文本（不到一个块大小）"""
    from chunker import chunk_text

    text = "只有一句话。"
    chunks = chunk_text(text, source="short.txt")

    assert len(chunks) == 1
    assert chunks[0]["text"] == text


def test_chunk_index_sequence():
    """测试块索引连续递增"""
    from chunker import chunk_text

    text = "这是内容。" * 100
    chunks = chunk_text(text, source="seq.txt")

    for i, chunk in enumerate(chunks):
        assert chunk["index"] == i


def test_chunk_section_separator():
    """测试中文章节标记作为分隔符"""
    from chunker import chunk_text

    # 用"一、"分隔的内容应该在同一个块中或正确分块
    text = "一、系统简介\n这是一个智能系统。\n二、主要功能\n包括问答和检索。"
    chunks = chunk_text(text, source="sections.txt")

    assert len(chunks) >= 1
    assert any("系统简介" in c["text"] for c in chunks)
