# 项目立项草案：JobDoc-RAG

这份文件保留的是“项目最初的想法和定位”，相当于项目的立项笔记。
如果你以后要写简历、准备面试或回顾为什么做这个项目，可以先看这里。

---

## 1. 项目主题

项目方向：

**面向岗位 JD / 文档资料的 RAG 问答系统**

推荐项目名：

**JobDoc-RAG：面向招聘 JD 与资料文档的智能问答系统**

---

## 2. 为什么选这个项目？

这个项目很适合当前阶段，因为它同时满足两个目标：

1. 贴近“AI 应用开发”
2. 能和你的实习准备形成闭环

你在面试里可以这样介绍：

> 我为了准备 AI 应用开发 / Python 开发实习，自己做了一个基于 RAG 的文档问答系统，用来对招聘 JD、技术资料、课程文档进行语义检索和问答。

这句话很自然，也很容易让面试官继续追问你的技术实现。

---

## 3. 核心功能设想

- 上传 PDF / Markdown / TXT 文档
- 文档切块
- embedding 建索引
- 向量检索
- LLM 生成回答
- 返回引用片段
- 支持“总结某份 JD 的要求 / 提炼技能 gap”

---

## 4. 技术栈建议

- Python
- FastAPI
- FAISS 或 Chroma
- OpenAI / compatible API
- pypdf / pymupdf

简单前端可选：

- Streamlit
- 或纯 API + Swagger

---

## 5. 面试亮点

这个项目后续可以重点讲这些点：

- RAG 基本链路
- 为什么要分块
- 如何设计 prompt
- 如何减少幻觉
- 如何返回引用来源
- 如何做文档解析和索引更新

---

## 6. 预期目录结构

```text
jobdoc-rag/
├─ app/
│  ├─ api/
│  │  └─ routes.py
│  ├─ core/
│  │  ├─ config.py
│  │  └─ logger.py
│  ├─ services/
│  │  ├─ document_loader.py
│  │  ├─ chunker.py
│  │  ├─ embedder.py
│  │  ├─ vector_store.py
│  │  └─ rag_pipeline.py
│  ├─ schemas/
│  │  ├─ request.py
│  │  └─ response.py
│  └─ main.py
├─ data/
│  ├─ raw/
│  └─ index/
├─ tests/
├─ scripts/
│  └─ ingest_demo.py
├─ docs/
│  ├─ architecture.md
│  └─ api_examples.md
├─ .env.example
├─ .gitignore
├─ requirements.txt
└─ README.md
```

---

## 7. 可直接写进简历的项目描述

- 基于 Python、FastAPI 与向量检索实现文档问答系统，支持 PDF/Markdown 文档解析、分块索引、语义检索与引用回答生成
- 设计 RAG 流程，完成 embedding、向量检索与 prompt 拼接，提高面向招聘 JD 与技术资料场景下的问答准确性
- 通过模块化服务拆分文档加载、索引构建与问答链路，提升系统可维护性与后续扩展能力
