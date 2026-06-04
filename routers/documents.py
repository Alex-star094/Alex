"""文档上传、列表、删除"""
import asyncio
import os
import shutil
from fastapi import APIRouter, UploadFile, File, HTTPException, Request

from config import MAX_UPLOAD_MB
from parser import parse_document
from chunker import chunk_text
from chroma_store import add_chunks, list_documents, delete_document

router = APIRouter(tags=["文档"])


@router.get("/workspace/{name}/documents")
async def api_list_documents(name: str, request: Request):
    """列出工作区文档（HTMX 请求返回 HTML 片段）"""
    docs = await asyncio.to_thread(list_documents, name)
    if request.headers.get("HX-Request"):
        templates = request.app.state.templates
        return templates.TemplateResponse(request, "partials/doc-list.html", {"documents": docs})
    return docs


@router.post("/upload/{workspace}")
async def api_upload(workspace: str, file: UploadFile = File(...), request: Request = None):
    """上传文档到指定工作区"""
    # 校验文件类型
    allowed_exts = {".pdf", ".docx", ".txt"}
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in allowed_exts:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件类型：{ext}，仅支持 {', '.join(allowed_exts)}"
        )

    # 校验大小
    if request:
        content_length = request.headers.get("content-length")
        if content_length and int(content_length) > MAX_UPLOAD_MB * 1024 * 1024:
            raise HTTPException(status_code=413, detail=f"文件过大，最大支持 {MAX_UPLOAD_MB}MB")

    # 按工作区隔离存储
    work_dir = f"./data/uploads/{workspace}"
    os.makedirs(work_dir, exist_ok=True)
    path = f"{work_dir}/{file.filename}"

    # 分块写入 + 大小限制
    actual_size = 0
    max_bytes = MAX_UPLOAD_MB * 1024 * 1024
    with open(path, "wb") as f:
        while chunk := await file.read(1024 * 1024):
            actual_size += len(chunk)
            if actual_size > max_bytes:
                f.close()
                os.remove(path)
                raise HTTPException(status_code=413, detail=f"文件过大，最大支持 {MAX_UPLOAD_MB}MB")
            f.write(chunk)

    text = parse_document(path)
    chunks = chunk_text(text, source=file.filename)
    await asyncio.to_thread(add_chunks, workspace, chunks)

    return {
        "message": f"已处理 {file.filename}，共 {len(chunks)} 个文本块",
        "chunks": len(chunks),
        "filename": file.filename
    }


@router.delete("/workspace/{name}/documents/{filename}")
async def api_delete_document(name: str, filename: str):
    """删除文档的向量索引和原始文件"""
    deleted = await asyncio.to_thread(delete_document, name, filename)
    if deleted == 0:
        raise HTTPException(status_code=404, detail=f"未找到文档 {filename}")
    file_path = f"./data/uploads/{name}/{filename}"
    if os.path.exists(file_path):
        os.remove(file_path)
    return {"message": f"已删除 {filename}，移除 {deleted} 个文本块"}
