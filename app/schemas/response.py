"""响应体数据模型。

这些类规定“后端返回给客户端的数据长什么样”。

把响应结构提前定义清楚有几个好处：

- 返回格式稳定
- 文档清楚
- 前端更容易联调
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """健康检查接口返回的数据。"""

    status: str
    project: str
    version: str
    indexed_chunks: int


class IngestResponse(BaseModel):
    """文档入库成功后返回的数据。"""

    document_id: str
    filename: str
    chunks_indexed: int
    source_path: str
    message: str


class SourceChunk(BaseModel):
    """单个引用片段的信息。

    `score` 越高，说明这个片段和用户问题越相关。
    """

    chunk_id: str
    document_id: str
    filename: str
    score: float
    text: str


class AnswerResponse(BaseModel):
    """问答接口返回的数据。

    重点字段：

    - `answer`：最终回答
    - `model`：当前使用的是哪种回答方式
    - `sources`：参与回答的引用片段
    """

    question: str
    answer: str
    model: str
    total_sources: int
    sources: list[SourceChunk] = Field(default_factory=list)
