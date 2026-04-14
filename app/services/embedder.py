"""Embedding 模块。

Embedding 的作用是：
把一段文本转换成一个数字向量（vector），
这样我们就可以用向量相似度来做语义检索。

本文件提供两种实现：

1. `HashingEmbedder`
   - 本地可运行
   - 不依赖外部 API
   - 适合项目骨架和演示
2. `OpenAICompatibleEmbedder`
   - 接入真实模型
   - 检索语义效果更好
   - 需要 API Key 和模型配置
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import urllib.request

from app.core.config import Settings


class BaseEmbedder:
    """Embedding 抽象基类。

    它定义了所有 embedder 都应该提供的统一接口：
    `embed_texts(texts) -> list[list[float]]`
    """

    provider_name = "base"

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        raise NotImplementedError


class HashingEmbedder(BaseEmbedder):
    """本地哈希向量器。

    这不是“真正的大模型 embedding”，
    但它有一个很大的优点：零配置就能跑通整个系统。

    原理可以粗略理解为：

    - 先把文本切成 token
    - 再通过哈希把 token 投影到固定维度的向量空间
    - 最后做归一化

    它适合教学和原型阶段，不适合正式高质量检索场景。
    """

    provider_name = "local-hashing"

    def __init__(self, dimension: int = 256) -> None:
        self.dimension = dimension

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """批量把多段文本转成向量。"""
        return [self._embed_single(text) for text in texts]

    def _embed_single(self, text: str) -> list[float]:
        """把单段文本转换成一个固定维度向量。"""
        vector = [0.0] * self.dimension

        for token in self._tokenize(text):
            # 用 token 的哈希值来决定：
            # 1) 落到向量的哪个位置
            # 2) 该位置加正数还是负数
            digest = hashlib.md5(token.encode("utf-8")).digest()
            index = int.from_bytes(digest[:4], "big") % self.dimension
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            vector[index] += sign

        # 归一化后，后续做余弦相似度比较会更稳定。
        norm = math.sqrt(sum(value * value for value in vector))
        if norm == 0:
            return vector

        return [value / norm for value in vector]

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        """把文本粗略分成 token。

        这里同时兼容英文单词、数字和常见中文字符范围。
        """
        return re.findall(r"[\w\u4e00-\u9fff]+", text.lower())


class OpenAICompatibleEmbedder(BaseEmbedder):
    """OpenAI-compatible embedding 接口封装。

    只要目标服务兼容 OpenAI 的 `/embeddings` 协议，
    理论上都可以通过这个类接入。
    """

    provider_name = "openai-compatible-embeddings"

    def __init__(self, api_key: str, base_url: str, model: str, timeout_seconds: int = 30) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout_seconds = timeout_seconds

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """调用远程 embedding API，批量生成向量。"""
        payload = json.dumps({"model": self.model, "input": texts}).encode("utf-8")
        request = urllib.request.Request(
            url=f"{self.base_url}/embeddings",
            data=payload,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )

        with urllib.request.urlopen(request, timeout=self.timeout_seconds) as response:
            data = json.loads(response.read().decode("utf-8"))

        # OpenAI 风格响应里每个 embedding 带有 index 字段，
        # 这里按 index 排序，保证输出顺序和输入顺序一致。
        return [item["embedding"] for item in sorted(data["data"], key=lambda item: item["index"])]


def build_embedder(settings: Settings) -> BaseEmbedder:
    """根据配置决定使用哪一种 embedder。

    优先级：

    1. 如果配置了 API Key 和 embedding model，就用远程真实 embedding
    2. 否则退回本地 hashing embedding
    """
    if settings.openai_api_key and settings.openai_embedding_model:
        return OpenAICompatibleEmbedder(
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url,
            model=settings.openai_embedding_model,
            timeout_seconds=settings.request_timeout_seconds,
        )

    return HashingEmbedder(dimension=settings.embedding_dimension)
