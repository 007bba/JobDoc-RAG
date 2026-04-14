"""`TextChunker` 的基础测试。

测试的目标不是覆盖所有极端情况，
而是验证最核心的一件事：

“一段较长文本能否被正确切成多个 chunk。”
"""

from __future__ import annotations

import unittest

from app.services.chunker import TextChunker
from app.services.document_loader import LoadedDocument


class TextChunkerTests(unittest.TestCase):
    """切块器相关测试。"""

    def test_chunk_document_creates_multiple_chunks(self) -> None:
        """验证长文本会被切成多个 chunk，且保留基础元数据。"""
        loader_output = LoadedDocument(
            document_id="doc-1",
            filename="demo.txt",
            source_path="demo.txt",
            content="Python FastAPI RAG 检索增强生成 " * 40,
        )
        chunker = TextChunker(chunk_size=80, chunk_overlap=20)

        chunks = chunker.chunk_document(loader_output)

        # 应该至少切出 2 个以上的 chunk。
        self.assertGreater(len(chunks), 1)
        # chunk 里要能保留原始文档 ID。
        self.assertEqual(chunks[0].document_id, "doc-1")
        # 每个 chunk 的长度不应超过设定的 chunk_size。
        self.assertTrue(all(len(chunk.text) <= 80 for chunk in chunks))
        # 第一个 chunk 的序号应该从 0 开始。
        self.assertEqual(chunks[0].index, 0)


if __name__ == "__main__":
    unittest.main()
