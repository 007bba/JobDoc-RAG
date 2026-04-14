"""API 路由定义文件。

这个文件里的每一个函数，基本都对应一个 HTTP 接口。

你可以把“路由”理解成：

- 当前端或脚本访问某个 URL
- FastAPI 会把请求交给这里的某个函数处理

本文件主要提供 3 类接口：

1. 健康检查：确认服务是否正常运行
2. 文档入库：上传文件或直接提交文本
3. 问答：根据已建立的知识库回答问题
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.core.config import get_settings
from app.schemas.request import IngestTextRequest, QuestionRequest
from app.schemas.response import AnswerResponse, HealthResponse, IngestResponse, SourceChunk
from app.services.rag_pipeline import RAGPipeline


router = APIRouter()


@lru_cache(maxsize=1)
def get_pipeline() -> RAGPipeline:
    """返回全局复用的 RAGPipeline 实例。

    为什么要缓存？

    因为 `RAGPipeline` 内部会初始化：

    - 文档加载器
    - 切块器
    - 向量存储
    - 回答生成器

    如果每次请求都重新创建一遍，会浪费性能。
    所以这里通过缓存，让整个应用共享同一个 pipeline。
    """
    settings = get_settings()
    settings.ensure_directories()
    return RAGPipeline(settings)


@router.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    """健康检查接口。

    这个接口通常用于：

    - 判断服务有没有启动成功
    - 被运维系统探测服务是否存活
    - 开发时快速看当前索引里已经有多少 chunk
    """
    settings = get_settings()
    pipeline = get_pipeline()
    return HealthResponse(
        status="ok",
        project=settings.project_name,
        version=settings.version,
        indexed_chunks=pipeline.indexed_chunks(),
    )


@router.post(
    "/documents/upload",
    response_model=IngestResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_document(file: UploadFile = File(...)) -> IngestResponse:
    """上传文档并立即建立索引。

    处理流程：

    1. 检查文件扩展名是否合法
    2. 读取上传内容
    3. 把原始文件保存到 `data/raw/`
    4. 调用 pipeline 完成解析、切块、向量化、入库
    5. 返回入库结果

    为什么先落盘再解析？
    因为这样更接近真实系统，后续方便做：

    - 文档管理
    - 重新索引
    - 问题排查
    """
    settings = get_settings()
    settings.ensure_directories()

    # 取文件名本身，避免用户传来的路径信息影响本地保存。
    filename = Path(file.filename or "document.txt").name
    suffix = Path(filename).suffix.lower()

    # 如果不是当前支持的文档类型，直接返回 400。
    if suffix not in settings.allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"只支持 {', '.join(settings.allowed_extensions)} 文档。",
        )

    # UploadFile.read() 会把上传文件内容读成 bytes。
    content = await file.read()
    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="上传文件为空。",
        )

    # 为了避免同名文件互相覆盖，这里给文件名前面加一个随机 uuid。
    target_path = settings.raw_data_dir / f"{uuid4().hex}_{filename}"
    target_path.write_bytes(content)

    try:
        result = get_pipeline().ingest_file(target_path)
    except ValueError as exc:
        # 如果索引失败，把刚写入的无效文件删掉，避免留下脏数据。
        target_path.unlink(missing_ok=True)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return IngestResponse(
        document_id=result.document_id,
        filename=result.filename,
        chunks_indexed=result.chunks_indexed,
        source_path=result.source_path,
        message="文档上传并索引完成。",
    )


@router.post(
    "/documents/text",
    response_model=IngestResponse,
    status_code=status.HTTP_201_CREATED,
)
def ingest_text(payload: IngestTextRequest) -> IngestResponse:
    """直接接收一段文本并建立索引。

    这个接口适合：

    - 开发调试
    - 写 demo
    - 不想先准备实体文件时快速验证流程

    跟上传文件相比，它省掉了“文件落盘”这一步。
    """
    try:
        result = get_pipeline().ingest_text(payload.filename, payload.content)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return IngestResponse(
        document_id=result.document_id,
        filename=result.filename,
        chunks_indexed=result.chunks_indexed,
        source_path=result.source_path,
        message="文本已写入索引。",
    )


@router.post("/qa/ask", response_model=AnswerResponse)
def ask_question(payload: QuestionRequest) -> AnswerResponse:
    """问答接口。

    处理流程：

    1. 接收用户问题
    2. 用问题生成 embedding
    3. 在向量库中检索最相关的 chunk
    4. 调用回答生成器组织答案
    5. 返回答案和引用片段

    这里返回 `sources` 很重要，因为它能让用户知道：
    “这个回答是根据哪些原文片段得出的”。
    """
    try:
        answer, hits, model_name = get_pipeline().ask(payload.question, payload.top_k)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return AnswerResponse(
        question=payload.question,
        answer=answer,
        model=model_name,
        total_sources=len(hits),
        sources=[
            SourceChunk(
                chunk_id=hit.chunk_id,
                document_id=hit.document_id,
                filename=hit.filename,
                score=round(hit.score, 4),
                text=hit.text,
            )
            for hit in hits
        ],
    )
