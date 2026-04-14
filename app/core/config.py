"""项目配置模块。

这个文件负责“把项目运行所需的配置集中管理起来”。

新手可以把它理解成：
项目启动时，会先来这里读取各种设置，例如：

- 项目名字
- API 前缀
- 原始文档存放目录
- 索引目录
- chunk 大小
- 是否配置了 OpenAI / compatible API

这样做的好处是：
以后你想改路径、模型名、chunk 参数时，不需要到处找代码，
只要改 `.env` 或这里的默认值即可。
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]


def _load_env_file(env_path: Path) -> None:
    """把 `.env` 文件里的键值对加载到环境变量中。

    为什么需要这一步？
    因为很多 Python 项目会把配置写到 `.env` 文件里，
    这样就能把“代码”和“运行参数”分开管理。

    这里没有额外依赖 `python-dotenv`，而是手写了一个非常轻量的读取器。
    它会：

    1. 检查 `.env` 是否存在
    2. 逐行读取
    3. 跳过空行、注释行
    4. 把 `KEY=VALUE` 这种格式写入 `os.environ`
    """
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip("'").strip('"')
        os.environ.setdefault(key, value)


def _resolve_path(path_value: str) -> Path:
    """把配置中的路径统一转换成绝对路径。

    例如：

    - 如果传入 `data/raw`，会自动拼接成项目根目录下的绝对路径
    - 如果本来就是 `E:\\xxx\\yyy` 这种绝对路径，就直接使用

    这样后面访问文件时更稳定，不容易因为工作目录变化而出错。
    """
    path = Path(path_value)
    return path if path.is_absolute() else BASE_DIR / path


@dataclass(slots=True)
class Settings:
    """项目运行时使用的配置对象。

    为什么不用一堆零散变量，而要封装成 `Settings`？

    因为这样更清晰：

    - `settings.project_name`
    - `settings.raw_data_dir`
    - `settings.chunk_size`

    看到名字就知道含义。

    `slots=True` 是一个轻量优化，表示这个数据类的字段是固定的。
    对新手来说，不理解也没关系，把它当作“更规范的配置容器”即可。
    """

    project_name: str
    version: str
    api_prefix: str
    raw_data_dir: Path
    index_data_dir: Path
    vector_store_path: Path
    chunk_size: int
    chunk_overlap: int
    default_top_k: int
    embedding_dimension: int
    request_timeout_seconds: int
    openai_api_key: str | None
    openai_base_url: str
    openai_embedding_model: str | None
    openai_chat_model: str | None
    allowed_extensions: tuple[str, ...]

    def ensure_directories(self) -> None:
        """确保项目运行时需要的目录已经存在。

        比如：

        - `data/raw/`：保存原始上传文档
        - `data/index/`：保存索引文件

        如果目录不存在，就自动创建，避免后续写文件时报错。
        """
        self.raw_data_dir.mkdir(parents=True, exist_ok=True)
        self.index_data_dir.mkdir(parents=True, exist_ok=True)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """返回全局唯一的一份配置对象。

    `@lru_cache(maxsize=1)` 的作用是缓存结果。
    也就是说：

    - 第一次调用时，真的去读取 `.env`
    - 后面再次调用时，直接复用已经创建好的 `Settings`

    这样能避免反复读取配置文件，也能保证项目各处拿到的是同一套配置。
    """
    # 先尝试从项目根目录加载 `.env` 配置。
    _load_env_file(BASE_DIR / ".env")

    # 这两个目录是整个项目最常用的持久化目录。
    raw_data_dir = _resolve_path(os.getenv("JOBDOC_RAW_DATA_DIR", "data/raw"))
    index_data_dir = _resolve_path(os.getenv("JOBDOC_INDEX_DATA_DIR", "data/index"))

    # 如果 `.env` 没有提供某些值，就使用这里的默认值。
    return Settings(
        project_name=os.getenv("PROJECT_NAME", "JobDoc-RAG"),
        version=os.getenv("APP_VERSION", "0.1.0"),
        api_prefix=os.getenv("API_PREFIX", "/api/v1"),
        raw_data_dir=raw_data_dir,
        index_data_dir=index_data_dir,
        vector_store_path=index_data_dir / "store.json",
        chunk_size=int(os.getenv("CHUNK_SIZE", "600")),
        chunk_overlap=int(os.getenv("CHUNK_OVERLAP", "120")),
        default_top_k=int(os.getenv("DEFAULT_TOP_K", "4")),
        embedding_dimension=int(os.getenv("EMBEDDING_DIMENSION", "256")),
        request_timeout_seconds=int(os.getenv("REQUEST_TIMEOUT_SECONDS", "30")),
        openai_api_key=os.getenv("OPENAI_API_KEY") or None,
        openai_base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
        openai_embedding_model=os.getenv("OPENAI_EMBEDDING_MODEL") or None,
        openai_chat_model=os.getenv("OPENAI_CHAT_MODEL") or None,
        allowed_extensions=(".pdf", ".md", ".txt"),
    )
