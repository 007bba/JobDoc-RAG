# JobDoc-RAG 学习版导读

这份文档是给“第一次系统阅读这个项目源码的人”准备的。

目标不是让你一次把所有细节都背下来，而是让你：

1. 知道应该先看哪个文件
2. 知道每个文件先看哪几行
3. 知道看完后自己应该能讲出什么

---

## 1. 最推荐的阅读方式

不要一上来就从头到尾硬读所有文件。

更高效的方式是分 3 轮：

### 第 1 轮：只看主链路

先搞清楚：

- 项目怎么启动
- 接口长什么样
- RAG 主流程怎么串起来

### 第 2 轮：再看底层模块

再去理解：

- 文档怎么读
- 文本怎么切块
- embedding 怎么生成
- 向量怎么存和检索

### 第 3 轮：最后看 demo 和测试

最后再看：

- 如何快速跑 demo
- 测试是怎么验证核心逻辑的

---

## 2. 建议阅读顺序总览

| 顺序 | 文件 | 先看哪几行 | 你先要搞懂什么 |
|---|---|---:|---|
| 0 | `README.md` | 88-144, 148-221 | 项目结构、主流程、怎么运行 |
| 1 | `app/main.py` | 1-25, 27-80 | FastAPI 应用怎么创建和启动 |
| 2 | `app/api/routes.py` | 1-34, 35-205 | 对外暴露了哪些接口 |
| 3 | `app/services/rag_pipeline.py` | 1-37, 141-241 | 整个 RAG 主链路怎么串起来 |
| 4 | `app/services/document_loader.py` | 1-34, 61-142 | 文档如何被读取和规范化 |
| 5 | `app/services/chunker.py` | 1-24, 49-137 | 文本为什么切块、怎么切块 |
| 6 | `app/services/embedder.py` | 1-29, 43-148 | 文本如何转向量、如何切换真实模型 |
| 7 | `app/services/vector_store.py` | 1-30, 42-152 | 向量如何保存和检索 |
| 8 | `app/core/config.py` | 1-30, 31-160 | 配置是怎么集中管理的 |
| 9 | `app/schemas/request.py` | 1-16, 17-38 | 请求体长什么样 |
| 10 | `app/schemas/response.py` | 1-16, 17-63 | 响应体长什么样 |
| 11 | `scripts/ingest_demo.py` | 1-35, 36-83 | 如何最快跑一遍 demo |
| 12 | `tests/test_chunker.py` | 1-16, 17-39 | 切块器是怎么被验证的 |
| 13 | `tests/test_vector_store.py` | 1-18, 19-60 | 检索逻辑是怎么被验证的 |

---

## 3. 逐文件学习导读

下面每个文件我都按“第一眼先看什么、第二眼再看什么”的方式写。

---

### 3.1 `app/main.py`

**推荐顺序：第 1 个看**

**第一眼先看：**

- `1-25`：文件头说明 + import  
  你先知道这个文件是 FastAPI 应用入口就够了。

**第二眼重点看：**

- `27-44`：`lifespan()`  
  看应用启动时做了什么。
- `47-76`：`create_app()`  
  看 FastAPI 对象是怎么创建的。
- `79-80`：`app = create_app()`  
  看 Uvicorn 实际导入的对象是谁。

**看完后你应该能回答：**

- 项目是从哪个文件启动的？
- 数据目录和日志是在什么时候初始化的？
- 路由是在哪里注册进去的？

---

### 3.2 `app/api/routes.py`

**推荐顺序：第 2 个看**

**第一眼先看：**

- `1-34`：文件头说明、依赖导入、`router = APIRouter()`

**第二眼重点看：**

- `35-52`：`get_pipeline()`  
  看为什么整个项目只复用一个 `RAGPipeline`。
- `56-72`：`health_check()`  
  看最简单接口长什么样。
- `80-137`：`upload_document()`  
  看文件上传后如何进入入库流程。
- `145-167`：`ingest_text()`  
  看“直接传文本”的简化路径。
- `171-205`：`ask_question()`  
  看问答接口最终如何返回答案和引用。

**看完后你应该能回答：**

- 当前项目一共有哪几个核心接口？
- 文件上传和纯文本入库有什么区别？
- 问答接口最后返回了哪些字段？

---

### 3.3 `app/services/rag_pipeline.py`

**推荐顺序：第 3 个看**

这是整个项目最核心的文件。

**第一眼先看：**

- `1-37`：文件头说明  
  先建立整体概念：这个文件负责把所有模块串起来。

**第二眼重点看：**

- `141-161`：`RAGPipeline.__init__()`  
  看 pipeline 由哪些模块组成。
- `163-171`：`ingest_file()` / `ingest_text()`  
  看入库入口。
- `173-203`：`ask()`  
  看问答主流程。
- `209-229`：`_ingest_loaded_document()`  
  看文档入库的真正链路。
- `231-241`：`_build_answer_generator()`  
  看回答生成器如何根据配置切换。

**第三眼再补：**

- `47-73`：`LocalAnswerGenerator`
- `76-138`：`OpenAICompatibleChatGenerator`

**看完后你应该能回答：**

- RAG 主链路在这个项目里是怎么落地的？
- 入库流程和问答流程分别走了哪些步骤？
- 为什么这个文件可以看作“总控中心”？

---

### 3.4 `app/services/document_loader.py`

**推荐顺序：第 4 个看**

**第一眼先看：**

- `1-34`：文件头说明 + `PdfReader` 导入保护
- `35-53`：`LoadedDocument`

**第二眼重点看：**

- `61-93`：`load_path()`  
  看本地文件是怎么读进来的。
- `95-116`：`from_text()`  
  看为什么可以直接传一段文本。
- `118-126`：`_read_pdf()`  
  看 PDF 解析逻辑。
- `129-142`：`_normalize_text()`  
  看文本清洗做了什么。

**看完后你应该能回答：**

- 为什么需要 `LoadedDocument` 这种统一结构？
- PDF 和 TXT / MD 的读取路径有什么不同？
- 文本规范化为什么要在这一层做？

---

### 3.5 `app/services/chunker.py`

**推荐顺序：第 5 个看**

**第一眼先看：**

- `1-24`：文件头说明
- `25-33`：`DocumentChunk`

**第二眼重点看：**

- `49-59`：`__init__()`  
  看 `chunk_size` 和 `chunk_overlap` 的约束。
- `61-81`：`chunk_document()`  
  看文档对象如何变成 chunk 对象。
- `83-121`：`split_text()`  
  这是切块的核心逻辑，必须认真看。
- `123-137`：`_find_boundary()`  
  看为什么尽量在换行和空格附近断开。

**看完后你应该能回答：**

- 为什么 RAG 要切块？
- overlap 在这里是怎么发挥作用的？
- `DocumentChunk` 和 `LoadedDocument` 的区别是什么？

---

### 3.6 `app/services/embedder.py`

**推荐顺序：第 6 个看**

**第一眼先看：**

- `1-29`：文件头说明
- `30-40`：`BaseEmbedder`

**第二眼重点看：**

- `43-93`：`HashingEmbedder`  
  这是默认能跑通项目的本地 embedding 方案。
- `96-129`：`OpenAICompatibleEmbedder`  
  看怎么接真实远程 embedding 接口。
- `132-148`：`build_embedder()`  
  看最终是如何做策略切换的。

**看完后你应该能回答：**

- 当前项目默认为什么不是直接调用真实 embedding？
- `HashingEmbedder` 的作用是什么？
- 如果以后接 OpenAI-compatible embedding，要改哪里？

---

### 3.7 `app/services/vector_store.py`

**推荐顺序：第 7 个看**

**第一眼先看：**

- `1-30`：文件头说明
- `31-39`：`RetrievalResult`

**第二眼重点看：**

- `42-57`：`SimpleVectorStore.__init__()`  
  看初始化时会不会加载已有索引。
- `59-87`：`upsert()`  
  看 chunk 和 embedding 是怎么存进去的。
- `89-109`：`search()`  
  看检索是怎么做的。
- `111-129`：`count()` / `_load()` / `_save()`  
  看基本持久化能力。
- `132-152`：`_cosine_similarity()`  
  看相似度是怎么算的。

**看完后你应该能回答：**

- 为什么这里叫 `SimpleVectorStore`？
- 当前检索逻辑是如何工作的？
- 如果以后换成 FAISS / Chroma，主要替换哪一层？

---

### 3.8 `app/core/config.py`

**推荐顺序：第 8 个看**

**第一眼先看：**

- `1-30`：文件头说明

**第二眼重点看：**

- `31-57`：`_load_env_file()`  
  看 `.env` 是怎么被读取的。
- `60-71`：`_resolve_path()`  
  看相对路径如何转成绝对路径。
- `75-120`：`Settings`  
  看项目有哪些核心配置。
- `109-120`：`ensure_directories()`  
  看运行时目录如何自动创建。
- `124-160`：`get_settings()`  
  看默认值和环境变量是怎么合并的。

**看完后你应该能回答：**

- 当前项目都有哪些关键配置？
- 为什么配置要集中管理，而不是散落在各个文件？
- `@lru_cache(maxsize=1)` 在这里的作用是什么？

---

### 3.9 `app/schemas/request.py`

**推荐顺序：第 9 个看**

**第一眼先看：**

- `1-16`：文件头说明
- `17-31`：`IngestTextRequest`
- `34-38`：`QuestionRequest`

**看完后你应该能回答：**

- 入库接口要求客户端传什么？
- 问答接口要求客户端传什么？
- 为什么 FastAPI 项目要单独写 schema？

---

### 3.10 `app/schemas/response.py`

**推荐顺序：第 10 个看**

**第一眼先看：**

- `1-16`：文件头说明

**第二眼重点看：**

- `17-23`：`HealthResponse`
- `26-33`：`IngestResponse`
- `36-46`：`SourceChunk`
- `49-63`：`AnswerResponse`

**看完后你应该能回答：**

- 为什么问答结果里要单独返回 `sources`？
- `IngestResponse` 和 `AnswerResponse` 分别解决什么问题？

---

### 3.11 `scripts/ingest_demo.py`

**推荐顺序：第 11 个看**

**第一眼先看：**

- `1-35`：文件头说明 + `DEMO_TEXT`

**第二眼重点看：**

- `36-45`：`post_json()`  
  看脚本如何发 HTTP 请求。
- `48-78`：`main()`  
  看 demo 如何先入库、再提问。
- `81-83`：脚本入口

**看完后你应该能回答：**

- 如果不用 Swagger，我怎么最快演示这个项目？
- 这个脚本依次调用了哪两个接口？

---

### 3.12 `tests/test_chunker.py`

**推荐顺序：第 12 个看**

**第一眼先看：**

- `1-16`：测试目的说明
- `17-39`：完整测试

**看完后你应该能回答：**

- 当前切块器最基本保证了什么？
- 为什么测试里只验证“长度、数量、元数据”这些基础点？

---

### 3.13 `tests/test_vector_store.py`

**推荐顺序：第 13 个看**

**第一眼先看：**

- `1-18`：测试目的说明
- `19-60`：完整测试

**看完后你应该能回答：**

- 向量库最基础的能力是什么？
- 为什么查询向量 `[0.9, 0.1]` 会更接近第一条记录？

---

## 4. 最适合你的“实际阅读路径”

如果你现在是为了面试准备，我建议你这样读：

### 第一天

1. `README.md`
2. `app/main.py`
3. `app/api/routes.py`
4. `app/services/rag_pipeline.py`

目标：你能把“项目整体怎么跑”讲清楚。

### 第二天

1. `document_loader.py`
2. `chunker.py`
3. `embedder.py`
4. `vector_store.py`

目标：你能把“RAG 的底层链路”讲清楚。

### 第三天

1. `config.py`
2. `schemas/*`
3. `scripts/ingest_demo.py`
4. `tests/*`

目标：你能把“工程结构为什么这样设计”讲清楚。

---

## 5. 读完这份导读后，你至少要能说清 5 件事

1. 项目启动入口在哪
2. 一共有哪几个 API
3. 文档入库链路怎么走
4. 问答链路怎么走
5. 后续如果要升级成更真实的 RAG 系统，应该优先改哪些地方

---

## 6. 推荐搭配阅读

如果你准备的是“学习 + 面试”双目标，建议搭配这两份文档一起看：

- `docs/study_checklist.md`
  - 更像按天推进的学习清单
  - 适合你每天照着执行
- `docs/interview_qa_cheatsheet.md`
  - 更像面试前复习提纲
  - 适合把项目讲得更自然
