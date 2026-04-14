"""日志配置模块。

日志可以理解成“程序运行时留下的记录”。

例如：

- 项目什么时候启动
- 哪一步报错了
- 某个接口调用是否成功

这个文件的作用就是统一设置日志输出格式，
让后续在 service 或 route 中记录日志时，样式一致。
"""

from __future__ import annotations

import logging
import os


def configure_logging() -> None:
    """初始化全局日志配置。

    当前做了两件事：

    1. 从环境变量 `LOG_LEVEL` 读取日志级别
       - `INFO`：常规运行信息
       - `WARNING`：警告
       - `ERROR`：错误
    2. 统一日志输出格式，方便排查问题
    """
    # 如果没有配置日志级别，就默认使用 INFO。
    level_name = os.getenv("LOG_LEVEL", "INFO").upper()
    level = getattr(logging, level_name, logging.INFO)

    # basicConfig 会影响整个 Python 进程里的默认日志行为。
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
