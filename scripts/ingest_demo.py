"""本地演示脚本。

这个脚本的目的不是提供正式功能，而是让你“最快看到项目跑起来”。

它会做两件事：

1. 调用 `/documents/text` 接口，把一段示例 JD 写入知识库
2. 调用 `/qa/ask` 接口，问一个问题并打印结果

如果你是第一次接触这个项目，推荐先跑这个脚本，
因为它比手动写 curl 更直观。
"""

from __future__ import annotations

import argparse
import json
import urllib.request


DEMO_TEXT = """
# Python AI 应用开发实习 JD

岗位职责：
1. 使用 Python 与 FastAPI 开发内部 AI 应用接口。
2. 参与招聘 JD、课程资料、技术文档的解析与知识库建设。
3. 配合完成向量检索、Prompt 设计与 RAG 问答功能开发。

任职要求：
1. 熟悉 Python、数据结构与常见 Web 框架。
2. 理解 Embedding、向量检索、Prompt Engineering 等概念。
3. 有良好的文档阅读能力，能够总结岗位要求与技能 gap。
"""


def post_json(url: str, payload: dict) -> dict:
    """向指定 URL 发送 JSON POST 请求，并返回解析后的 JSON 结果。"""
    request = urllib.request.Request(
        url=url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def main() -> None:
    """脚本入口。

    运行方式：

    ```bash
    python scripts/ingest_demo.py
    ```

    如果 API 地址不是默认的 `http://127.0.0.1:8000/api/v1`，
    可以通过 `--base-url` 参数覆盖。
    """
    parser = argparse.ArgumentParser(description="JobDoc-RAG 本地演示脚本")
    parser.add_argument("--base-url", default="http://127.0.0.1:8000/api/v1", help="API 地址")
    args = parser.parse_args()

    # 第一步：先把示例文本写入知识库。
    ingest_response = post_json(
        f"{args.base_url}/documents/text",
        {"filename": "demo_jd.md", "content": DEMO_TEXT},
    )
    print("Ingest response:")
    print(json.dumps(ingest_response, ensure_ascii=False, indent=2))

    # 第二步：基于刚才写入的内容发起一个问题。
    ask_response = post_json(
        f"{args.base_url}/qa/ask",
        {"question": "这个岗位更看重哪些技能？", "top_k": 3},
    )
    print("\nAsk response:")
    print(json.dumps(ask_response, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    # 只有直接执行这个文件时，才会运行 main()。
    main()
