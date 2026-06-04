from langchain_text_splitters import RecursiveCharacterTextSplitter
from config import CHUNK_SIZE, CHUNK_OVERLAP

# 中文文档结构分隔符：段落 → 句子 → 标题标记 → 子句
_SEPARATORS = [
    "\n\n", "\n",
    "。", "！", "？", "；",
    "一、", "二、", "三、", "四、", "五、", "六、", "七、", "八、", "九、", "十、",
    "（一）", "（二）", "（三）", "（四）", "（五）",
    "1.", "2.", "3.", "4.", "5.",
    " ",
    "",
]


def chunk_text(text: str, source: str) -> list:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=_SEPARATORS
    )
    chunks = splitter.split_text(text)
    return [{"text": c, "source": source, "index": i} for i, c in enumerate(chunks)]