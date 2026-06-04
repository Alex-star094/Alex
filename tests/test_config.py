"""配置模块测试"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_config_defaults():
    """测试默认配置值"""
    from config import OLLAMA_MODEL, OLLAMA_BASE_URL, CHUNK_SIZE, CHUNK_OVERLAP, TOP_K, MAX_UPLOAD_MB

    assert isinstance(OLLAMA_MODEL, str) and len(OLLAMA_MODEL) > 0
    assert OLLAMA_BASE_URL.startswith("http")
    assert 100 <= CHUNK_SIZE <= 2000
    assert 0 <= CHUNK_OVERLAP < CHUNK_SIZE
    assert 1 <= TOP_K <= 20
    assert 1 <= MAX_UPLOAD_MB <= 500


def test_config_types():
    """测试配置值类型"""
    from config import CHUNK_SIZE, CHUNK_OVERLAP, TOP_K, MAX_UPLOAD_MB

    assert isinstance(CHUNK_SIZE, int)
    assert isinstance(CHUNK_OVERLAP, int)
    assert isinstance(TOP_K, int)
    assert isinstance(MAX_UPLOAD_MB, int)
