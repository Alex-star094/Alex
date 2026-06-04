"""工作区 CRUD"""
import asyncio
import shutil
import os
from fastapi import APIRouter

from chroma_store import list_workspaces, get_workspace_stats, delete_workspace

router = APIRouter(prefix="/workspace", tags=["工作区"])


@router.get("/workspaces")
async def api_list_workspaces():
    """列出所有工作区"""
    return await asyncio.to_thread(list_workspaces)


@router.get("/{name}")
async def api_workspace_stats(name: str):
    """获取工作区详情"""
    return await asyncio.to_thread(get_workspace_stats, name)


@router.delete("/{name}")
async def api_delete_workspace(name: str):
    """删除工作区及其所有上传文件"""
    await asyncio.to_thread(delete_workspace, name)
    work_dir = f"./data/uploads/{name}"
    if os.path.exists(work_dir):
        await asyncio.to_thread(shutil.rmtree, work_dir)
    return {"message": f"已删除工作区 {name}"}
