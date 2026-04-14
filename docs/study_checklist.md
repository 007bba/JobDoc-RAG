# JobDoc-RAG 3 天学习任务清单

这份文档适合你按天推进。

目标不是“看完所有文件”，而是：

- 第 1 天先会讲整体
- 第 2 天讲清 RAG 细节
- 第 3 天讲清工程设计和扩展方向

建议每天学习时长：

- 最少 60 分钟
- 理想 90~120 分钟

---

## 第 1 天：先把项目整体讲清楚

### 今日目标

今天结束前，你至少要能自己讲清楚这 3 件事：

- 这个项目是干什么的
- 整个系统怎么启动
- 文档入库和问答的大致流程是什么

### 今日阅读顺序

1. `README.md`
2. `app/main.py`
3. `app/api/routes.py`
4. `app/services/rag_pipeline.py`

### 今日任务清单

- [ ] 阅读 `README.md` 的项目介绍、运行方式、主流程部分
- [ ] 打开 `app/main.py`，看懂 `lifespan()` 和 `create_app()`
- [ ] 打开 `app/api/routes.py`，看懂 3 个核心接口
- [ ] 打开 `app/services/rag_pipeline.py`，先只看 `RAGPipeline` 相关方法
- [ ] 画一张你自己的主流程图（哪怕画得很简单）
- [ ] 用自己的话说一遍“入库流程”
- [ ] 用自己的话说一遍“问答流程”

### 今天必须会回答的问题

1. 项目启动入口在哪？
2. 有哪些核心接口？
3. 文档是怎么进入知识库的？
4. 用户提问后系统做了哪些步骤？

### 今天建议动手做的事

- [ ] 启动项目：`uvicorn app.main:app --reload`
- [ ] 打开 Swagger：`http://127.0.0.1:8000/docs`
- [ ] 手动调用 `/health`
- [ ] 手动调用 `/documents/text`
- [ ] 手动调用 `/qa/ask`

### 今天的输出物

今天结束时，你最好在纸上或笔记里写出这段话：

> 这是一个面向 JD 和技术资料的 RAG 问答系统，文档先经过解析、切块、向量化和索引，提问时先检索相关片段，再生成回答并返回引用来源。

---

## 第 2 天：把 RAG 细节和底层逻辑讲清楚

### 今日目标

今天结束前，你至少要能讲清楚：

- 为什么要切块
- 为什么要 overlap
- embedding 在这里是干什么的
- 检索是怎么做的

### 今日阅读顺序

1. `app/services/document_loader.py`
2. `app/services/chunker.py`
3. `app/services/embedder.py`
4. `app/services/vector_store.py`

### 今日任务清单

- [ ] 看懂 `LoadedDocument` 和 `DocumentChunk` 的区别
- [ ] 看懂 `DocumentLoader.load_path()` 和 `from_text()`
- [ ] 看懂 `TextChunker.split_text()` 的 while 循环
- [ ] 看懂 `chunk_size` 和 `chunk_overlap` 的作用
- [ ] 看懂 `HashingEmbedder` 的大致原理
- [ ] 看懂 `build_embedder()` 为什么能切换实现
- [ ] 看懂 `SimpleVectorStore.upsert()` 和 `search()`
- [ ] 看懂 `_cosine_similarity()` 的用途

### 今天必须会回答的问题

1. 为什么 RAG 不能直接拿整篇文档去检索？
2. overlap 有什么作用？
3. 当前项目默认为什么用本地 hashing embedding？
4. 当前项目是怎么计算“哪个 chunk 更相关”的？

### 今天建议动手做的事

- [ ] 试着把 `CHUNK_SIZE` 改小一点，再重新体验入库效果
- [ ] 想一想：如果文档更长，会发生什么变化？
- [ ] 想一想：如果把 `SimpleVectorStore` 换成 FAISS，主要改哪一层？

### 今天的输出物

今天结束时，你最好能顺口说出这段：

> 当前项目会先把文档切成多个 chunk，再给每个 chunk 建 embedding。用户提问时先把问题也转成向量，然后用余弦相似度去找最相关的 chunk，最后基于这些 chunk 组织回答。

---

## 第 3 天：把工程设计、测试和扩展讲清楚

### 今日目标

今天结束前，你至少要能讲清楚：

- 为什么要分层
- schema 层的作用是什么
- 配置为什么要集中管理
- 后续准备怎么扩展

### 今日阅读顺序

1. `app/core/config.py`
2. `app/schemas/request.py`
3. `app/schemas/response.py`
4. `scripts/ingest_demo.py`
5. `tests/test_chunker.py`
6. `tests/test_vector_store.py`
7. `docs/interview_qa_cheatsheet.md`

### 今日任务清单

- [ ] 看懂 `Settings` 里有哪些核心配置
- [ ] 看懂 `get_settings()` 为什么要缓存
- [ ] 看懂 request / response schema 的作用
- [ ] 看懂 demo 脚本是如何串两个接口的
- [ ] 看懂两个测试分别验证了什么
- [ ] 读一遍面试 Q&A 小抄
- [ ] 把最常见的 5 个问题换成你自己的说法

### 今天必须会回答的问题

1. 为什么 API 层和 service 层要分开？
2. 为什么需要 schema？
3. 为什么配置要统一管理？
4. 当前测试覆盖了哪些基础能力？
5. 如果继续做下去，你会优先优化什么？

### 今天建议动手做的事

- [ ] 运行测试：`python -m unittest discover -s tests`
- [ ] 试着不用看文档，自己口头讲一遍项目
- [ ] 把你最不熟的一段回答重新写成自己的口语版

### 今天的输出物

今天结束时，你最好能讲出这段：

> 这个项目在工程上做了比较清晰的分层：API 层负责接口，schemas 层负责数据结构，services 层负责核心业务逻辑，core 层负责配置和日志。这样后面不管是换向量库还是换模型，都只需要改更集中的模块。

---

## 最后一天晚上的“面试前 15 分钟复习法”

如果明天就要面试，按下面顺序快速过一遍：

### 第一步：看 3 分钟

- `README.md` 的“90 秒版介绍”

### 第二步：看 5 分钟

- `docs/interview_qa_cheatsheet.md`

重点看：

- 为什么切块
- 为什么 overlap
- 怎么减少幻觉
- 为什么返回引用
- 为什么现在没直接上 FAISS / Chroma

### 第三步：看 5 分钟

- `docs/learning_guide.md`

重点看：

- `app/main.py`
- `app/api/routes.py`
- `app/services/rag_pipeline.py`

### 第四步：最后 2 分钟

闭上文档，直接口头说一遍：

1. 项目做什么
2. 技术链路是什么
3. 为什么这样设计
4. 后续会怎么升级

只要你能顺畅说完这 4 点，面试里的这个项目基本就能稳住。
