"""页面渲染 + 健康检查"""
import asyncio
import urllib.request
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

from config import OLLAMA_BASE_URL

router = APIRouter(tags=["页面"])


@router.get("/", response_class=HTMLResponse)
async def index(request: Request):
    templates = request.app.state.templates
    return templates.TemplateResponse(request, "index.html")


@router.get("/health")
async def health():
    """健康检查：验证 Ollama 和 ChromaDB 连通性"""
    # 检查 Ollama
    ollama_ok = False
    try:
        def _check():
            req = urllib.request.Request(f"{OLLAMA_BASE_URL}/api/tags")
            with urllib.request.urlopen(req, timeout=5) as resp:
                return resp.status == 200
        ollama_ok = await asyncio.to_thread(_check)
    except Exception:
        pass

    # 检查 ChromaDB
    chroma_ok = False
    try:
        from chroma_store import client as chroma_client
        chroma_client.list_collections()
        chroma_ok = True
    except Exception:
        pass

    return {
        "status": "ok" if (ollama_ok and chroma_ok) else "degraded",
        "ollama": ollama_ok,
        "chromadb": chroma_ok
    }
