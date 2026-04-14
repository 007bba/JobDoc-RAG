"""`SimpleVectorStore` 的基础测试。

这个测试主要验证两件事：

1. 数据能否成功写入索引
2. 检索时是否能把更相似的结果排在前面
"""

from __future__ import annotations

import shutil
import unittest
from pathlib import Path

from app.services.chunker import DocumentChunk
from app.services.vector_store import SimpleVectorStore


class SimpleVectorStoreTests(unittest.TestCase):
    """向量存储相关测试。"""

    def test_upsert_and_search(self) -> None:
        """验证 upsert 后可以按相似度正确检索。"""
        # 这里把临时测试目录放在项目内，
        # 是为了兼容当前环境的沙箱限制。
        temp_dir = Path("tests/.tmp_vector_store")
        shutil.rmtree(temp_dir, ignore_errors=True)
        temp_dir.mkdir(parents=True, exist_ok=True)

        try:
            store = SimpleVectorStore(temp_dir / "store.json")
            chunks = [
                DocumentChunk(
                    chunk_id="chunk-1",
                    document_id="doc-1",
                    filename="jd.md",
                    text="需要 Python、FastAPI 和 RAG 基础。",
                    index=0,
                ),
                DocumentChunk(
                    chunk_id="chunk-2",
                    document_id="doc-2",
                    filename="notes.md",
                    text="课程资料强调数据库与系统设计能力。",
                    index=0,
                ),
            ]

            store.upsert(chunks, [[1.0, 0.0], [0.0, 1.0]])
            results = store.search([0.9, 0.1], top_k=1)

            # 应该已经成功写入 2 条记录。
            self.assertEqual(store.count(), 2)
            # 只取 top1，所以结果数量应该是 1。
            self.assertEqual(len(results), 1)
            # 查询向量更接近第一条，因此应该检索到 jd.md。
            self.assertEqual(results[0].filename, "jd.md")
        finally:
            # 测试结束后把临时目录删掉，避免污染仓库。
            shutil.rmtree(temp_dir, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
