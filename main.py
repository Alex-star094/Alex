"""RAG 文档问答系统 — 应用入口"""
import os
import time
import logging
import urllib.request
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware

from config import OLLAMA_BASE_URL, OLLAMA_MODEL
from routers.pages import router as pages_router
from routers.workspaces import router as workspaces_router
from routers.documents import router as documents_router
from routers.query import router as query_router

# ── 日志 ──
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("rag")


# ── 启动校验 ──
@asynccontextmanager
async def lifespan(app: FastAPI):
    """启动时校验关键服务连通性"""
    issues = []

    try:
        req = urllib.request.Request(f"{OLLAMA_BASE_URL}/api/tags")
        with urllib.request.urlopen(req, timeout=5) as resp:
            if resp.status != 200:
                issues.append(f"Ollama 返回异常状态码: {resp.status}")
    except Exception as e:
        issues.append(f"Ollama 不可用 ({OLLAMA_BASE_URL}): {e}")

    try:
        from chroma_store import client as chroma_client
        chroma_client.list_collections()
    except Exception as e:
        issues.append(f"ChromaDB 不可用: {e}")

    if issues:
        logger.warning("⚠ 启动校验发现问题:\n  " + "\n  ".join(issues))
    else:
        logger.info("✓ Ollama + ChromaDB 连通性校验通过")
    logger.info(f"LLM 模型: {OLLAMA_MODEL}（可通过 .env 中 OLLAMA_MODEL 修改）")

    yield  # 应用运行期间

    logger.info("RAG 系统已关闭")


# ── 应用工厂 ──
app = FastAPI(title="RAG 文档问答系统", version="1.0.0", lifespan=lifespan)

# CORS
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# 目录
os.makedirs("data/uploads", exist_ok=True)
os.makedirs("static", exist_ok=True)
os.makedirs("templates/partials", exist_ok=True)

# 模板 & 静态文件
templates = Jinja2Templates(directory="templates")
app.state.templates = templates
app.mount("/static", StaticFiles(directory="static"), name="static")


# ── 中间件 ──
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    elapsed = time.time() - start
    logger.info(f"{request.method} {request.url.path} → {response.status_code} ({elapsed:.3f}s)")
    return response


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error on {request.method} {request.url.path}: {exc}")
    return JSONResponse(status_code=500, content={"error": True, "message": str(exc)})


# ── 注册路由 ──
app.include_router(pages_router)
app.include_router(workspaces_router)
app.include_router(documents_router)
app.include_router(query_router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
