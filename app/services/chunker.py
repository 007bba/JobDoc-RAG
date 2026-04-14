"""文本切块模块。

RAG 的核心步骤之一就是“切块”。

为什么不能把整篇文档直接拿去做检索？

因为：

1. 文档太长时，embedding 和检索效果会变差
2. 返回整篇文档给模型太浪费上下文窗口
3. 更细粒度的 chunk 更容易定位到真正相关的信息

所以这里负责把长文本拆成多个小片段。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from app.services.document_loader import LoadedDocument


@dataclass(slots=True)
class DocumentChunk:
    """文档切块后的统一数据结构。"""

    chunk_id: str
    document_id: str
    filename: str
    text: str
    index: int
    metadata: dict[str, Any] = field(default_factory=dict)


class TextChunker:
    """一个简单的字符级文本切块器。

    当前策略：

    - 按字符长度切分
    - 尽量在换行或空格附近断开
    - 保留一部分 overlap（重叠区域）

    overlap 的目的：
    避免一句话刚好被切成两半，导致语义丢失。
    """

    def __init__(self, chunk_size: int = 600, chunk_overlap: int = 120) -> None:
        """初始化切块参数。

        - `chunk_size`：每块最大长度
        - `chunk_overlap`：相邻两块之间保留多少重叠内容
        """
        if chunk_overlap >= chunk_size:
            raise ValueError("chunk_overlap 必须小于 chunk_size。")

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk_document(self, document: LoadedDocument) -> list[DocumentChunk]:
        """把一个文档对象切成多个 chunk。"""
        chunks: list[DocumentChunk] = []

        for index, text in enumerate(self.split_text(document.content)):
            chunks.append(
                DocumentChunk(
                    chunk_id=f"{document.document_id}-{index}",
                    document_id=document.document_id,
                    filename=document.filename,
                    text=text,
                    index=index,
                    metadata={
                        **document.metadata,
                        "source_path": document.source_path,
                        "chunk_index": index,
                    },
                )
            )

        return chunks

    def split_text(self, text: str) -> list[str]:
        """把纯文本切分成多个字符串片段。

        这个方法是切块逻辑的核心。
        它通过一个 `while` 循环不断向后推进：

        1. 先按 `chunk_size` 预估结束位置
        2. 尝试在更自然的边界断开
        3. 保存当前块
        4. 回退一小段 overlap，再继续下一块
        """
        if not text.strip():
            return []

        results: list[str] = []
        start = 0
        total_length = len(text)

        while start < total_length:
            # 先按最大长度粗略决定当前 chunk 的结束位置。
            end = min(total_length, start + self.chunk_size)
            if end < total_length:
                boundary = self._find_boundary(text, start, end)
                if boundary > start:
                    # 如果找到了更自然的断点，就优先在那里切。
                    end = boundary

            chunk = text[start:end].strip()
            if chunk:
                results.append(chunk)

            if end >= total_length:
                break

            # 下一块不要从 end 直接开始，而是往前回退一点，
            # 这样前后两块会保留重叠信息。
            start = max(end - self.chunk_overlap, start + 1)

        return results

    def _find_boundary(self, text: str, start: int, end: int) -> int:
        """尽量找到更自然的切分边界。

        当前优先尝试：

        1. 换行符
        2. 空格

        同时要求边界不要离 `start` 太近，
        否则会出现 chunk 特别短的问题。
        """
        boundary_floor = start + int(self.chunk_size * 0.6)
        newline_boundary = text.rfind("\n", boundary_floor, end)
        space_boundary = text.rfind(" ", boundary_floor, end)
        return max(newline_boundary, space_boundary)
