"""FastAPI 应用入口文件。

如果把整个项目比作一家餐厅：

- `services/` 是后厨，真正负责做菜
- `schemas/` 是菜单格式，规定点单和出菜长什么样
- `api/routes.py` 是服务员，负责接单
- `main.py` 就像餐厅的大门和开门流程

也就是说：
`main.py` 负责创建 FastAPI 应用，并把所有路由注册进去。
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from app.api.routes import router
from app.core.config import get_settings
from app.core.logger import configure_logging


@asynccontextmanager
async def lifespan(_: FastAPI):
    """定义应用启动和关闭时要执行的动作。

    `lifespan` 是 FastAPI 提供的一种生命周期机制。
    这里在应用启动时做两件事：

    1. 确保数据目录存在
    2. 初始化日志

    `yield` 之前的代码：应用启动前执行
    `yield` 之后的代码：应用关闭时执行

    当前项目暂时没有关闭清理逻辑，所以 `yield` 后面为空。
    """
    settings = get_settings()
    settings.ensure_directories()
    configure_logging()
    yield


def create_app() -> FastAPI:
    """创建并返回 FastAPI 应用实例。

    这是整个服务真正的“组装入口”。
    这里做的事情包括：

    - 读取配置
    - 创建 FastAPI 对象
    - 设置标题、版本、说明
    - 注册 API 路由
    - 提供根路径跳转到 `/docs`

    以后如果项目增加中间件、CORS、异常处理器，也通常会放在这里。
    """
    settings = get_settings()

    app = FastAPI(
        title=settings.project_name,
        version=settings.version,
        description="面向招聘 JD、课程资料与技术文档的 RAG 问答系统骨架。",
        lifespan=lifespan,
    )
    app.include_router(router, prefix=settings.api_prefix, tags=["jobdoc-rag"])

    @app.get("/", include_in_schema=False)
    def root() -> RedirectResponse:
        """访问根路径时，自动跳转到 Swagger 文档页面。"""
        return RedirectResponse(url="/docs")

    return app


# 这一行会在 `uvicorn app.main:app --reload` 启动时被导入使用。
app = create_app()
