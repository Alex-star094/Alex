from openai import OpenAI
from config import OLLAMA_BASE_URL, OLLAMA_MODEL

PROMPT_TEMPLATE = """你是一个文档助手，根据以下内容回答问题。
如果内容中没有答案，请说"文档中未找到相关信息"。

{history}
参考内容：
{context}

问题：{question}"""


def _build_prompt(context: str, question: str, history: list = None) -> str:
    """构建 prompt，可选注入对话历史"""
    history_text = ""
    if history:
        lines = ["历史对话："]
        for h in history[-6:]:  # 最多保留最近 3 轮（6 条消息）
            role = "用户" if h["role"] == "user" else "助手"
            lines.append(f"{role}：{h['content']}")
        lines.append("")
        history_text = "\n".join(lines)
    return PROMPT_TEMPLATE.format(history=history_text, context=context, question=question)


def generate_answer(context: str, question: str, history: list = None) -> str:
    """同步生成完整回答"""
    prompt = _build_prompt(context, question, history)
    client = OpenAI(base_url=f"{OLLAMA_BASE_URL}/v1", api_key="ollama")
    resp = client.chat.completions.create(
        model=OLLAMA_MODEL,
        messages=[{"role": "user", "content": prompt}]
    )
    return resp.choices[0].message.content


def generate_answer_stream(context: str, question: str, history: list = None):
    """流式生成回答，逐 token yield"""
    prompt = _build_prompt(context, question, history)
    client = OpenAI(base_url=f"{OLLAMA_BASE_URL}/v1", api_key="ollama")
    stream = client.chat.completions.create(
        model=OLLAMA_MODEL,
        messages=[{"role": "user", "content": prompt}],
        stream=True
    )
    for chunk in stream:
        content = chunk.choices[0].delta.content
        if content:
            yield content
