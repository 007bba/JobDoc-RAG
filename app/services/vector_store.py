"""向量存储模块。

向量存储的职责是：

1. 保存 chunk 和它们对应的 embedding
2. 根据用户问题的 embedding，找出最相似的 chunk

当前为了让项目从零开始更容易跑通，
这里没有直接接 FAISS / Chroma，
而是先做了一个最小实现：`SimpleVectorStore`。

它把所有数据写进一个 JSON 文件，适合：

- 学习项目结构
- 本地演示
- 原型验证
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Sequence

from app.services.chunker import DocumentChunk


@dataclass(slots=True)
class RetrievalResult:
    """检索结果对象。"""

    chunk_id: str
    document_id: str
    filename: str
    text: str
    score: float
    metadata: dict[str, Any] = field(default_factory=dict)


class SimpleVectorStore:
    """一个非常简单的文件型向量库。

    它不是高性能方案，但非常适合新手理解原理：

    - 入库：把 chunk 和向量保存到 JSON
    - 检索：逐条计算相似度
    - 排序：取前 top_k 条结果

    这也是最容易讲清楚的一版实现。
    """

    def __init__(self, index_path: Path) -> None:
        self.index_path = index_path
        self._records: list[dict[str, Any]] = []
        self._load()

    def upsert(self, chunks: Sequence[DocumentChunk], embeddings: Sequence[Sequence[float]]) -> int:
        """新增或更新一批 chunk 的向量记录。

        `upsert` = update + insert

        含义是：

        - 如果某个 `chunk_id` 不存在，就插入
        - 如果已经存在，就覆盖更新
        """
        if len(chunks) != len(embeddings):
            raise ValueError("chunks 与 embeddings 数量不一致。")

        # 先转成字典，方便按 chunk_id 覆盖更新。
        records_by_id = {record["chunk_id"]: record for record in self._records}

        for chunk, embedding in zip(chunks, embeddings, strict=True):
            records_by_id[chunk.chunk_id] = {
                "chunk_id": chunk.chunk_id,
                "document_id": chunk.document_id,
                "filename": chunk.filename,
                "text": chunk.text,
                "metadata": chunk.metadata,
                "embedding": list(embedding),
            }

        self._records = list(records_by_id.values())
        self._save()
        return len(chunks)

    def search(self, query_embedding: Sequence[float], top_k: int = 4) -> list[RetrievalResult]:
        """根据查询向量，找出最相似的若干个 chunk。"""
        results: list[RetrievalResult] = []

        for record in self._records:
            # 逐条计算余弦相似度。
            score = self._cosine_similarity(query_embedding, record["embedding"])
            results.append(
                RetrievalResult(
                    chunk_id=record["chunk_id"],
                    document_id=record["document_id"],
                    filename=record["filename"],
                    text=record["text"],
                    score=score,
                    metadata=record["metadata"],
                )
            )

        # 分数从高到低排序，分数越高说明越相关。
        results.sort(key=lambda item: item.score, reverse=True)
        return results[:top_k]

    def count(self) -> int:
        """返回当前索引里一共有多少条 chunk 记录。"""
        return len(self._records)

    def _load(self) -> None:
        """从磁盘加载已有索引。"""
        if not self.index_path.exists():
            self._records = []
            return

        self._records = json.loads(self.index_path.read_text(encoding="utf-8"))

    def _save(self) -> None:
        """把当前索引保存到磁盘。"""
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        self.index_path.write_text(
            json.dumps(self._records, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    @staticmethod
    def _cosine_similarity(left: Sequence[float], right: Sequence[float]) -> float:
        """计算两个向量的余弦相似度。

        结果范围通常在 -1 到 1 之间：

        - 越接近 1：越相似
        - 越接近 0：相关性弱
        - 越接近 -1：方向相反
        """
        if not left or not right:
            return 0.0

        length = min(len(left), len(right))
        dot_product = sum(left[index] * right[index] for index in range(length))
        left_norm = math.sqrt(sum(left[index] * left[index] for index in range(length)))
        right_norm = math.sqrt(sum(right[index] * right[index] for index in range(length)))

        if left_norm == 0 or right_norm == 0:
            return 0.0

        return dot_product / (left_norm * right_norm)
