"""请求体数据模型。

这些类用于定义“客户端传给后端的数据格式”。

好处是：

- FastAPI 会自动做参数校验
- Swagger 会自动生成接口文档
- 代码里字段含义更明确
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class IngestTextRequest(BaseModel):
    """直接写入文本知识库时的请求体。

    例如客户端会传：

    ```json
    {
      "filename": "backend_jd.md",
      "content": "需要熟悉 Python、FastAPI、RAG ..."
    }
    ```
    """

    filename: str = Field(..., min_length=1, description="文档文件名，如 jd_backend.md")
    content: str = Field(..., min_length=1, description="待索引的文档正文")


class QuestionRequest(BaseModel):
    """问答接口的请求体。"""

    question: str = Field(..., min_length=1, description="用户问题")
    top_k: int | None = Field(default=None, ge=1, le=10, description="返回的检索片段数量")
