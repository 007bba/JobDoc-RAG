"""RAG 主流程编排模块。

如果你想理解这个项目“真正怎么跑起来”，
最值得读的就是这个文件。

它把前面几个模块串起来：

1. 文档加载
2. 文本切块
3. 生成 embedding
4. 存入向量库
5. 检索相关片段
6. 组织最终回答

也就是说，它是这个项目的“主链路总控”。
"""

from __future__ import annotations

import json
import logging
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

from app.core.config import Settings
from app.services.chunker import TextChunker
from app.services.document_loader import DocumentLoader, LoadedDocument
from app.services.embedder import build_embedder
from app.services.vector_store import RetrievalResult, SimpleVectorStore


logger = logging.getLogger(__name__)


@dataclass(slots=True)
class IngestResult:
    """文档入库结果。"""

    document_id: str
    filename: str
    chunks_indexed: int
    source_path: str


class LocalAnswerGenerator:
    """本地回答生成器。

    它不调用大模型，只是把检索结果整理成可读的引用式回答。

    作用：

    - 保证项目在没有 API Key 时也能工作
    - 方便新手先跑通完整流程
    - 适合做最小原型验证
    """

    provider_name = "local-grounded-summary"

    def generate(self, question: str, hits: Sequence[RetrievalResult]) -> str:
        """根据检索到的片段生成一个简单的本地回答。"""
        lines = [f"问题：{question}", "", "当前骨架默认使用本地检索式回答，相关引用如下："]

        for index, hit in enumerate(hits, start=1):
            # 把原始 chunk 压成更短的摘要片段，避免输出过长。
            snippet = " ".join(hit.text.split())
            snippet = snippet[:180] + "..." if len(snippet) > 180 else snippet
            lines.append(f"{index}. [{hit.filename}] {snippet}")

        lines.append("")
        lines.append("如需更自然的生成式回答，可在 .env 中配置 OPENAI_CHAT_MODEL 与 API Key。")
        return "\n".join(lines)


class OpenAICompatibleChatGenerator:
    """OpenAI-compatible 聊天补全封装。

    当你在 `.env` 中配置了：

    - `OPENAI_API_KEY`
    - `OPENAI_CHAT_MODEL`

    pipeline 就会优先使用这个回答生成器。
    """

    provider_name = "openai-compatible-chat"

    def __init__(self, api_key: str, base_url: str, model: str, timeout_seconds: int = 30) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout_seconds = timeout_seconds

    def generate(self, question: str, hits: Sequence[RetrievalResult]) -> str:
        """把检索结果拼成 prompt，然后调用远程聊天接口生成答案。"""
        context_blocks = []
        for index, hit in enumerate(hits, start=1):
            context_blocks.append(f"[{index}] 来源: {hit.filename}\n{hit.text}")

        # 这里的 prompt 强调“只能基于上下文回答”，
        # 是为了尽量减少幻觉。
        context = "\n\n".join(context_blocks)
        prompt = (
            "你是一个面向招聘 JD 与技术资料的问答助手。"
            "只能基于提供的上下文回答；如果上下文不足，请明确说信息不足。"
            "回答时优先中文，并尽量提炼岗位要求、技能点和证据来源。\n\n"
            f"问题：{question}\n\n上下文：\n{context}"
        )

        payload = json.dumps(
            {
                "model": self.model,
                "temperature": 0.2,
                "messages": [
                    {
                        "role": "system",
                        "content": "你回答时必须严格基于检索上下文，不要编造不存在的内容。",
                    },
                    {"role": "user", "content": prompt},
                ],
            }
        ).encode("utf-8")

        request = urllib.request.Request(
            url=f"{self.base_url}/chat/completions",
            data=payload,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )

        with urllib.request.urlopen(request, timeout=self.timeout_seconds) as response:
            data = json.loads(response.read().decode("utf-8"))

        return data["choices"][0]["message"]["content"].strip()


class RAGPipeline:
    """RAG 主流程对象。

    这是项目最核心的类。
    它负责把所有组件组装起来，并对外暴露两个主要能力：

    - `ingest_*`：入库
    - `ask`：问答
    """

    def __init__(self, settings: Settings) -> None:
        """根据配置初始化整条 RAG 链路。"""
        self.settings = settings
        self.loader = DocumentLoader()
        self.chunker = TextChunker(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
        )
        self.embedder = build_embedder(settings)
        self.vector_store = SimpleVectorStore(settings.vector_store_path)
        self.answer_generator = self._build_answer_generator()

    def ingest_file(self, file_path: Path) -> IngestResult:
        """读取本地文件并完成索引。"""
        document = self.loader.load_path(file_path)
        return self._ingest_loaded_document(document)

    def ingest_text(self, filename: str, content: str) -> IngestResult:
        """接收一段纯文本并完成索引。"""
        document = self.loader.from_text(filename=filename, content=content)
        return self._ingest_loaded_document(document)

    def ask(self, question: str, top_k: int | None = None) -> tuple[str, list[RetrievalResult], str]:
        """执行一次完整问答。

        关键步骤：

        1. 对用户问题做 embedding
        2. 去向量库检索 top_k 个相关片段
        3. 把片段交给回答生成器
        4. 返回答案、引用片段和模型名
        """
        cleaned_question = question.strip()
        if not cleaned_question:
            raise ValueError("问题不能为空。")

        # 如果知识库还是空的，就没法做检索，直接给出提示。
        if self.vector_store.count() == 0:
            return "知识库还是空的，请先上传或索引文档。", [], self.answer_generator.provider_name

        query_embedding = self.embedder.embed_texts([cleaned_question])[0]
        hits = self.vector_store.search(query_embedding, top_k or self.settings.default_top_k)

        try:
            answer = self.answer_generator.generate(cleaned_question, hits)
        except Exception as exc:  # pragma: no cover
            # 如果远程 LLM 调用失败，自动退回本地回答，
            # 这样整个问答接口不会直接崩掉。
            logger.warning("LLM 回答失败，切换为本地回答: %s", exc)
            fallback = LocalAnswerGenerator()
            return fallback.generate(cleaned_question, hits), hits, fallback.provider_name

        return answer, hits, self.answer_generator.provider_name

    def indexed_chunks(self) -> int:
        """返回当前索引中已经保存了多少个 chunk。"""
        return self.vector_store.count()

    def _ingest_loaded_document(self, document: LoadedDocument) -> IngestResult:
        """把已经加载好的文档对象写入知识库。

        这里是“入库链路”的关键：

        文档 -> chunk -> embedding -> vector store
        """
        chunks = self.chunker.chunk_document(document)
        if not chunks:
            raise ValueError("文档切块结果为空，无法建立索引。")

        # 先为每个 chunk 生成向量，再统一写入向量库。
        embeddings = self.embedder.embed_texts([chunk.text for chunk in chunks])
        chunks_indexed = self.vector_store.upsert(chunks, embeddings)

        return IngestResult(
            document_id=document.document_id,
            filename=document.filename,
            chunks_indexed=chunks_indexed,
            source_path=document.source_path,
        )

    def _build_answer_generator(self) -> LocalAnswerGenerator | OpenAICompatibleChatGenerator:
        """根据配置选择回答生成器。"""
        if self.settings.openai_api_key and self.settings.openai_chat_model:
            return OpenAICompatibleChatGenerator(
                api_key=self.settings.openai_api_key,
                base_url=self.settings.openai_base_url,
                model=self.settings.openai_chat_model,
                timeout_seconds=self.settings.request_timeout_seconds,
            )

        return LocalAnswerGenerator()
