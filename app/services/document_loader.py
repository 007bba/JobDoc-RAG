"""文档加载模块。

它负责做的事情很简单但非常关键：
把各种来源的文档内容，统一整理成项目内部可处理的格式。

当前支持：

- PDF
- Markdown
- TXT

为什么必须有这一层？

因为 RAG 后面的切块、embedding、检索流程，
都希望输入是统一的纯文本结构，而不是杂乱的原始文件。
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from uuid import uuid4

try:
    from pypdf import PdfReader
except ImportError:  # pragma: no cover
    # 如果用户没有安装 pypdf，程序依然可以跑 TXT / MD 流程，
    # 只是暂时不能解析 PDF。
    PdfReader = None


@dataclass(slots=True)
class LoadedDocument:
    """统一后的文档对象。

    无论原始输入是文件还是文本，最终都会被整理成这个结构。

    字段说明：

    - `document_id`：文档唯一标识
    - `filename`：文档名
    - `source_path`：原始来源路径或来源名
    - `content`：清洗后的纯文本内容
    - `metadata`：附加信息，例如后缀名
    """

    document_id: str
    filename: str
    source_path: str
    content: str
    metadata: dict[str, Any] = field(default_factory=dict)


class DocumentLoader:
    """负责读取不同类型文档的加载器。"""

    supported_extensions = {".pdf", ".md", ".txt"}

    def load_path(self, file_path: Path) -> LoadedDocument:
        """从本地文件路径读取文档。

        这个方法会：

        1. 判断文件类型
        2. 选择合适的读取方式
        3. 规范化文本内容
        4. 返回统一的 `LoadedDocument`
        """
        suffix = file_path.suffix.lower()
        if suffix not in self.supported_extensions:
            raise ValueError(f"暂不支持的文档类型: {suffix}")

        # PDF 需要特殊解析；文本类文件可以直接按 utf-8 读取。
        if suffix == ".pdf":
            content = self._read_pdf(file_path)
        else:
            content = file_path.read_text(encoding="utf-8")

        # 读取出来的原始内容通常会有多余空行、换行符差异等问题，
        # 所以统一做一次简单清洗。
        normalized = self._normalize_text(content)
        if not normalized:
            raise ValueError("文档内容为空，无法建立索引。")

        return LoadedDocument(
            document_id=uuid4().hex,
            filename=file_path.name,
            source_path=str(file_path),
            content=normalized,
            metadata={"suffix": suffix},
        )

    def from_text(self, filename: str, content: str) -> LoadedDocument:
        """把一段直接传入的文本包装成文档对象。

        这个方法主要服务于：

        - demo
        - 测试
        - 直接通过 API 提交文本
        """
        normalized = self._normalize_text(content)
        if not normalized:
            raise ValueError("文本内容为空，无法建立索引。")

        # 如果用户没有给后缀名，就默认按 txt 处理。
        suffix = Path(filename).suffix.lower() or ".txt"
        return LoadedDocument(
            document_id=uuid4().hex,
            filename=filename,
            source_path=filename,
            content=normalized,
            metadata={"suffix": suffix, "source": "inline"},
        )

    def _read_pdf(self, file_path: Path) -> str:
        """读取 PDF 文件中的文本内容。"""
        if PdfReader is None:
            raise ValueError("未安装 pypdf，暂时无法解析 PDF 文档。")

        reader = PdfReader(str(file_path))
        # 逐页提取文本，再拼接成一个完整字符串。
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages)

    @staticmethod
    def _normalize_text(content: str) -> str:
        """做最基础的文本清洗。

        当前只做了两类处理：

        1. 统一换行符
        2. 把过多连续空行压缩掉

        这一步不追求“高级清洗”，
        重点是保证后续切块阶段不会被格式噪声干扰太多。
        """
        content = content.replace("\r\n", "\n").replace("\r", "\n")
        content = re.sub(r"\n{3,}", "\n\n", content)
        return content.strip()
