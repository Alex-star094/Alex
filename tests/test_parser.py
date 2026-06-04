"""文档解析模块测试"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tempfile
from pathlib import Path


def test_parse_txt_utf8():
    """测试 UTF-8 TXT 解析"""
    from parser import parse_document

    content = "这是一段测试文本。\n包含多行内容。"
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as f:
        f.write(content)
        tmp_path = f.name

    try:
        result = parse_document(tmp_path)
        assert "测试文本" in result
        assert "多行内容" in result
    finally:
        os.unlink(tmp_path)


def test_parse_txt_gbk():
    """测试 GBK 编码 TXT 自动识别"""
    from parser import parse_document

    content = "GBK编码的中文测试文本"
    with tempfile.NamedTemporaryFile(mode="wb", suffix=".txt", delete=False) as f:
        f.write(content.encode("gbk"))
        tmp_path = f.name

    try:
        result = parse_document(tmp_path)
        assert "GBK编码" in result
        assert "中文测试" in result
    finally:
        os.unlink(tmp_path)


def test_parse_unsupported_extension():
    """测试不支持的文件类型抛异常"""
    from parser import parse_document
    import pytest

    with pytest.raises(ValueError, match="不支持的文件类型"):
        parse_document("test.xyz")


def test_parse_docx():
    """测试 DOCX 解析"""
    from parser import parse_document
    from docx import Document

    with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as f:
        doc = Document()
        doc.add_paragraph("这是第一段")
        doc.add_paragraph("这是第二段")
        doc.save(f.name)
        tmp_path = f.name

    try:
        result = parse_document(tmp_path)
        assert "第一段" in result
        assert "第二段" in result
    finally:
        os.unlink(tmp_path)
