import chromadb
from chromadb.utils.embedding_functions import OllamaEmbeddingFunction
from config import OLLAMA_BASE_URL

client = chromadb.PersistentClient(path="./data/chroma_db")

ef = OllamaEmbeddingFunction(
    url=f"{OLLAMA_BASE_URL}/api/embeddings",
    model_name="nomic-embed-text"
)


def get_collection(workspace: str):
    return client.get_or_create_collection(name=workspace, embedding_function=ef)


def add_chunks(workspace: str, chunks: list):
    col = get_collection(workspace)
    col.add(
        documents=[c["text"] for c in chunks],
        metadatas=[{"source": c["source"]} for c in chunks],
        ids=[f"{c['source']}_{c['index']}" for c in chunks]
    )


def search(workspace: str, query: str, top_k: int = 4) -> list:
    """返回 [{"text": ..., "source": ..., "index": ...}, ...]"""
    col = get_collection(workspace)
    if col.count() == 0:
        return []
    results = col.query(query_texts=[query], n_results=top_k, include=["documents", "metadatas"])
    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]
    if not docs:
        return []
    out = []
    for i, (doc, meta) in enumerate(zip(docs, metas)):
        if doc:
            out.append({
                "text": doc,
                "source": meta.get("source", "unknown") if meta else "unknown",
                "index": i
            })
    return out


def list_workspaces() -> list:
    """列出所有工作区及其统计信息"""
    collections = client.list_collections()
    workspaces = []
    for c in collections:
        workspaces.append({
            "name": c.name,
            "chunk_count": c.count()
        })
    return workspaces


def list_documents(workspace: str) -> list:
    """列出指定工作区内所有不重复的文档及其块数"""
    try:
        col = get_collection(workspace)
    except Exception:
        return []
    if col.count() == 0:
        return []
    results = col.get(include=["metadatas"])
    if not results["metadatas"]:
        return []
    doc_map = {}
    for meta in results["metadatas"]:
        source = meta.get("source", "unknown")
        doc_map[source] = doc_map.get(source, 0) + 1
    return [{"filename": s, "chunks": c} for s, c in doc_map.items()]


def delete_document(workspace: str, filename: str) -> int:
    """删除指定文档的所有向量块，返回删除数量"""
    col = get_collection(workspace)
    before = col.count()
    col.delete(where={"source": filename})
    after = col.count()
    return before - after


def delete_workspace(workspace: str):
    """删除整个工作区"""
    try:
        client.delete_collection(name=workspace)
    except Exception:
        pass


def get_workspace_stats(workspace: str) -> dict:
    """获取工作区统计：文档数 + 总块数"""
    try:
        col = get_collection(workspace)
    except Exception:
        return {"name": workspace, "doc_count": 0, "chunk_count": 0}
    docs = list_documents(workspace)
    return {
        "name": workspace,
        "doc_count": len(docs),
        "chunk_count": col.count()
    }
