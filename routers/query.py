"""问答查询（同步 + SSE 流式）"""
import asyncio
import json
import logging
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from chroma_store import search
from llm import generate_answer, generate_answer_stream

logger = logging.getLogger("rag")
router = APIRouter(tags=["问答"])


class QueryRequest(BaseModel):
    question: str
    workspace: str = "default"
    history: list = []


@router.post("/query")
async def api_query(req: QueryRequest):
    """同步查询（向后兼容）"""
    docs = await asyncio.to_thread(search, req.workspace, req.question)
    if not docs:
        return {"answer": "工作区为空或未找到相关文档，请先上传文档。", "sources": []}
    context = "\n---\n".join(d["text"] for d in docs)
    answer = await asyncio.to_thread(generate_answer, context, req.question, req.history or None)
    return {"answer": answer, "sources": docs}


@router.get("/query/stream")
async def api_query_stream(question: str, workspace: str = "default", history: str = "[]"):
    """SSE 流式查询，供前端 EventSource 调用"""
    try:
        history_list = json.loads(history) if history else None
    except json.JSONDecodeError:
        history_list = None

    docs = await asyncio.to_thread(search, workspace, question)
    if not docs:
        async def empty_gen():
            yield f"data: {json.dumps({'done': True, 'sources': [], 'answer': '工作区为空或未找到相关文档，请先上传文档。'}, ensure_ascii=False)}\n\n"
        return StreamingResponse(empty_gen(), media_type="text/event-stream")

    context = "\n---\n".join(d["text"] for d in docs)

    async def event_generator():
        try:
            for token in generate_answer_stream(context, question, history_list):
                yield f"data: {json.dumps({'token': token}, ensure_ascii=False)}\n\n"
            yield f"data: {json.dumps({'done': True, 'sources': docs}, ensure_ascii=False)}\n\n"
        except Exception as e:
            logger.error(f"Stream error: {e}")
            yield f"data: {json.dumps({'error': True, 'message': str(e)}, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive", "X-Accel-Buffering": "no"}
    )
