# RAG 文档问答系统

基于检索增强生成（RAG）的轻量级文档问答系统。上传 PDF/DOCX/TXT 文档后，即可用自然语言提问，系统从文档中检索相关内容并由本地 LLM 生成回答。

**纯本地运行** · 无需云端 API · 零前端构建工具链

## 特性

- 📄 **多格式文档解析** — PDF、DOCX、TXT
- 🔍 **向量语义检索** — ChromaDB + Ollama Embedding
- 💬 **流式问答** — SSE 逐 token 实时输出
- 📂 **多工作区** — 隔离不同项目的文档
- 🎨 **现代 Web UI** — Alpine.js + HTMX + Tailwind CSS，三栏布局
- 🏠 **纯本地 LLM** — 基于 Ollama，数据不出本机

## 架构

```
用户 → 浏览器 (Alpine.js + HTMX)
         │
    FastAPI (Routers)
    ┌────┼────┬──────────┐
    │    │    │          │
    ▼    ▼    ▼          ▼
  pages docs workspaces query
    │    │    │          │
    └────┼────┘          │
         ▼               ▼
    ChromaDB          Ollama
  (向量存储)        (LLM 生成)
```

```
rag-system/
├── main.py              # 应用入口 & 中间件
├── config.py            # 配置管理
├── llm.py               # LLM 调用 (同步 + 流式)
├── parser.py            # 文档解析
├── chunker.py           # 文本分块
├── chroma_store.py      # 向量存储 CRUD
├── routers/             # API 路由模块
│   ├── pages.py         #   页面 + 健康检查
│   ├── workspaces.py    #   工作区 CRUD
│   ├── documents.py     #   文档上传/列表/删除
│   └── query.py         #   同步 + SSE 流式查询
├── templates/
│   ├── index.html       #   主页面
│   └── partials/
│       └── doc-list.html
├── tests/               # 测试
├── requirements.txt
└── .env                 # 环境配置
```

## 快速开始

### 前置条件

- Python 3.10+
- [Ollama](https://ollama.com/) 已安装并运行
- 已拉取所需模型：

```bash
# Embedding 模型（必需）
ollama pull nomic-embed-text

# LLM 模型（默认 llama3，可替换）
ollama pull llama3
```

### 安装

```bash
# 克隆项目
git clone <repo-url> && cd rag-system

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量（已提供默认值，通常无需修改）
cp .env.example .env  # 或直接编辑 .env
```

### 启动

```bash
python main.py
```

浏览器打开 **http://localhost:8000** → 上传文档 → 开始提问。

### 配置 (.env)

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `OLLAMA_MODEL` | `llama3` | LLM 模型名称 |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama 服务地址 |
| `CHUNK_SIZE` | `300` | 文本分块大小（字符数） |
| `CHUNK_OVERLAP` | `80` | 分块重叠量 |
| `TOP_K` | `4` | 检索返回的块数 |
| `MAX_UPLOAD_MB` | `50` | 最大上传文件大小 (MB) |

## API 文档

启动后访问 **http://localhost:8000/docs** 查看 Swagger 文档。

### 主要端点

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/` | 前端页面 |
| `GET` | `/health` | 健康检查 |
| `GET` | `/workspaces` | 工作区列表 |
| `GET` | `/workspace/{name}` | 工作区详情 |
| `DELETE` | `/workspace/{name}` | 删除工作区 |
| `GET` | `/workspace/{name}/documents` | 文档列表 |
| `POST` | `/upload/{workspace}` | 上传文档 |
| `DELETE` | `/workspace/{name}/documents/{filename}` | 删除文档 |
| `POST` | `/query` | 同步查询 |
| `GET` | `/query/stream` | SSE 流式查询 |

## 运行测试

```bash
python -m pytest tests/ -v
```

## 技术栈

**后端**: FastAPI · ChromaDB · Ollama (OpenAI 兼容 API) · LangChain Text Splitters · pdfplumber · python-docx

**前端**: Alpine.js · HTMX · Tailwind CSS (CDN) · Jinja2 — 零 npm 依赖

## License

MIT
