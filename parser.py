import pdfplumber
from docx import Document
from pathlib import Path

# 常见中文文本编码，按优先级尝试
_TXT_ENCODINGS = ["utf-8", "gbk", "gb2312", "gb18030", "latin-1"]


def _read_txt(file_path: str) -> str:
    """读取文本文件，自动尝试多种中文编码"""
    raw = Path(file_path).read_bytes()
    for enc in _TXT_ENCODINGS:
        try:
            return raw.decode(enc)
        except (UnicodeDecodeError, LookupError):
            continue
    # 最终兜底：replace 模式不抛异常
    return raw.decode("utf-8", errors="replace")


def parse_document(file_path: str) -> str:
    ext = Path(file_path).suffix.lower()
    if ext == ".pdf":
        with pdfplumber.open(file_path) as pdf:
            return "\n".join(p.extract_text() or "" for p in pdf.pages)
    elif ext == ".docx":
        doc = Document(file_path)
        return "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    elif ext == ".txt":
        return _read_txt(file_path)
    else:
        raise ValueError(f"不支持的文件类型：{ext}")