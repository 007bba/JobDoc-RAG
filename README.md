# JobDoc-RAG

一个面向招聘 JD、课程资料、技术文档的 RAG 问答系统骨架。

这个项目很适合拿来做：

- AI 应用开发练手项目
- Python / FastAPI 作品集项目
- 面试中可讲的 RAG 项目

如果你是第一次接触这个项目，建议把这份 README 当成“项目导览 + 上手教程”来看。

---

## 1. 这个项目能做什么？

当前版本已经支持：

1. 上传 PDF / Markdown / TXT 文档
2. 把文档切分成多个 chunk
3. 为 chunk 建立向量索引
4. 根据问题做语义检索
5. 返回基于检索结果生成的回答
6. 返回引用片段，方便解释“答案从哪来”

你可以把它理解成：

> “给文档建一个可问答的知识库。”

---

## 2. 为什么这个项目适合面试讲？

因为它覆盖了很多面试里常见但又比较实战的点：

- FastAPI 接口设计
- 文档解析
- 文本切块
- embedding 与向量检索
- Prompt 设计
- 如何减少幻觉
- 如何返回引用来源
- 模块化分层设计

你在面试里可以很自然地说：

> 我为了准备 AI 应用开发 / Python 开发实习，自己做了一个基于 RAG 的文档问答系统，用来对招聘 JD、技术资料、课程文档进行语义检索和问答。

---

## 3. 当前版本用了什么技术？

### 后端框架

- Python
- FastAPI

### 文档处理

- `pypdf`：解析 PDF

### 向量检索

- 当前骨架默认使用本地文件型向量存储 `SimpleVectorStore`
- 后续可替换为 FAISS 或 Chroma

### 模型接入

- 默认：本地 hashing embedding + 本地引用式回答
- 可选：OpenAI-compatible embedding / chat 接口

---

## 4. 为什么默认不是直接调用 OpenAI？

因为新手最常见的问题不是“效果不够强”，而是“项目先跑不起来”。

所以当前项目默认设计成：

- 没有 API Key 也能跑通
- 没有外部模型也能演示流程
- 后续再逐步升级为真实模型

这会让你更容易先理解项目结构，再继续优化效果。

---

## 5. 项目目录说明

```text
jobdoc-rag/
├─ app/
│  ├─ api/              # 路由层：定义接口
│  ├─ core/             # 核心基础能力：配置、日志
│  ├─ services/         # 业务层：文档加载、切块、向量化、检索、RAG 流程
│  ├─ schemas/          # 数据模型：请求体 / 响应体
│  └─ main.py           # FastAPI 应用入口
├─ data/
│  ├─ raw/              # 原始上传文档
│  └─ index/            # 向量索引文件
├─ docs/
│  ├─ architecture.md   # 架构说明
│  ├─ api_examples.md   # 接口调用示例
│  └─ plans/            # 设计记录
├─ scripts/
│  └─ ingest_demo.py    # 一键演示脚本
├─ tests/               # 基础测试
├─ .env.example         # 环境变量示例
├─ .gitignore           # Git 忽略规则
├─ requirements.txt     # 项目依赖
└─ README.md            # 项目说明
```

---

## 6. 先理解一下这个项目的运行流程

### 文档入库流程

```text
上传文件 / 提交文本
        ↓
DocumentLoader 读取内容
        ↓
TextChunker 切块
        ↓
Embedder 生成向量
        ↓
SimpleVectorStore 保存索引
```

### 问答流程

```text
用户提问
   ↓
问题转成向量
   ↓
检索最相关 chunk
   ↓
回答生成器整理答案
   ↓
返回答案 + 引用片段
```

---

## 7. 如何从零开始运行这个项目？

下面假设你在 Windows PowerShell 环境中操作。

### 第一步：创建虚拟环境

```bash
python -m venv .venv
```

### 第二步：激活虚拟环境

```bash
.venv\Scripts\activate
```

### 第三步：安装依赖

```bash
pip install -r requirements.txt
```

### 第四步：复制环境变量文件

```bash
copy .env.example .env
```

### 第五步：启动后端服务

```bash
uvicorn app.main:app --reload
```

启动后可以打开：

- Swagger 文档：`http://127.0.0.1:8000/docs`
- 健康检查：`http://127.0.0.1:8000/api/v1/health`

---

## 8. 第一次运行时推荐怎么测试？

最推荐的顺序是：

### 方案 A：最简单，直接跑演示脚本

先启动服务，再执行：

```bash
python scripts/ingest_demo.py
```

这个脚本会：

1. 自动写入一段示例 JD 文本
2. 自动发起一次问答
3. 把结果打印出来

### 方案 B：自己用 Swagger 手动点接口

先访问：

```text
http://127.0.0.1:8000/docs
```

然后按这个顺序操作：

1. 调用 `/api/v1/health`
2. 调用 `/api/v1/documents/text`
3. 调用 `/api/v1/qa/ask`

这样最容易理解整个流程。

---

## 9. 当前项目里的核心文件应该先看哪些？

如果你是第一次读源码，推荐顺序如下：

1. `app/main.py`
   - 先看项目怎么启动
2. `app/api/routes.py`
   - 看有哪些接口
3. `app/services/rag_pipeline.py`
   - 看整个 RAG 主流程
4. `app/services/document_loader.py`
   - 看文档怎么读取
5. `app/services/chunker.py`
   - 看文本怎么切块
6. `app/services/embedder.py`
   - 看文本怎么转向量
7. `app/services/vector_store.py`
   - 看向量怎么保存和检索

---

## 10. 当前版本的限制是什么？

为了让项目先跑通，当前版本做了很多“骨架优先”的选择：

1. 向量库还是简化版 JSON 存储
2. 默认 embedding 不是真实大模型，而是本地 hashing
3. 默认回答生成不是最强 LLM，而是本地引用式总结
4. 还没有文档删除、重建索引、增量更新等高级功能

这不是缺点，反而是当前阶段的合理设计：
先完成结构，再逐步升级能力。

---

## 11. 如果想接入真实模型，要改哪里？

你只需要在 `.env` 里补上这些配置：

```env
OPENAI_API_KEY=你的_key
OPENAI_EMBEDDING_MODEL=你的_embedding模型名
OPENAI_CHAT_MODEL=你的chat模型名
```

可选地，如果你接的是兼容 OpenAI 协议的第三方服务，再设置：

```env
OPENAI_BASE_URL=https://你的服务地址/v1
```

配置后：

- embedding 会优先走远程接口
- 回答生成也会优先走远程 chat completion

---

## 12. 我应该继续做哪些扩展？

如果你准备把这个项目继续做成更完整的作品集项目，优先建议：

1. 接入真实 embedding 和 chat 模型
2. 替换为 FAISS / Chroma
3. 增加文档删除 / 更新 / 重建索引
4. 增加按文档名、类别的过滤
5. 增加“JD 总结”“技能 gap 分析”专门接口
6. 增加一个 Streamlit 或前端页面

---

## 13. 这个项目里已经加了哪些“新手友好”内容？

为了让你后续更容易自己读懂和讲清楚，我已经把项目补成了：

- 代码文件有模块说明
- 类和函数有中文 docstring
- 关键逻辑处有逐步注释
- `.env.example` 有字段解释
- `requirements.txt` 有依赖用途说明
- `docs/` 下有架构文档和接口示例

所以你后面不只是“能运行”，还可以“能讲清楚”。

---

## 14. 面试讲解稿（可直接背，也可以按你的话改）

这一部分我按“实习面试最常见场景”给你准备了几版。
建议你优先背熟 **90 秒版**，因为它最实用。

### 14.1 30 秒版

> 我做了一个面向招聘 JD 和技术资料的 RAG 问答系统。  
> 用户可以上传 PDF、Markdown 或 TXT 文档，系统会先做文档解析、文本切块、向量化和语义检索，再基于检索到的片段生成回答，并返回引用来源。  
> 这个项目主要是为了练习 FastAPI、Python 工程化拆分，以及 RAG 的完整基本链路。

### 14.2 90 秒版

> 我做的这个项目叫 JobDoc-RAG，是一个面向招聘 JD、课程资料和技术文档的智能问答系统。  
> 整个系统后端是用 Python 和 FastAPI 写的，主要流程是：先把上传的 PDF、Markdown、TXT 文档解析成纯文本，然后做分块，再给每个 chunk 建立 embedding，存入向量索引。用户提问时，系统会先把问题转成向量，检索最相关的几个片段，再基于这些片段生成回答，并把引用片段一起返回。  
> 在工程实现上，我把项目拆成了配置层、接口层、schemas 层和 services 层，其中 services 里又拆成了 document loader、chunker、embedder、vector store 和 rag pipeline，方便后续替换底层实现。  
> 当前基础版默认使用本地 hashing embedding 和本地引用式回答，这样即使没有外部 API Key 也能先把链路跑通；同时我也预留了 OpenAI-compatible 接口，后续可以很自然升级成真实 embedding 和 LLM。

### 14.3 3 分钟版（适合面试官追问后展开讲）

你可以按下面 4 段展开：

#### 第一段：项目背景

> 我做这个项目的出发点是，一方面想练习 AI 应用开发里最常见的 RAG 场景，另一方面也想把它和自己准备实习结合起来，所以我选了招聘 JD、课程资料、技术文档这种比较贴近实际的知识库内容。

#### 第二段：技术链路

> 整个链路分两部分：一个是入库，一个是问答。  
> 入库时，系统先读取文档内容，再切成多个 chunk，然后对 chunk 做 embedding，最后存进向量索引。  
> 问答时，系统先对用户问题做 embedding，再从索引里找最相关的 top-k 片段，然后把这些片段交给回答生成器，最后返回答案和来源引用。

#### 第三段：为什么这样设计

> 我把功能拆成 document_loader、chunker、embedder、vector_store 和 rag_pipeline，是为了让职责更清晰。  
> 比如以后我要把本地 JSON 向量库换成 FAISS 或 Chroma，只需要主要改 vector_store；如果我要从本地 hashing embedding 升级到真实 embedding 模型，主要改 embedder 和配置就够了。  
> 这种拆分方式让项目更适合迭代，也更适合在面试里解释。

#### 第四段：我重点考虑了哪些问题

> 一个是为什么要切块，因为整篇文档直接做 embedding 效果会比较差，而且检索粒度太粗；  
> 另一个是为什么要返回引用，因为这样可以减少“黑盒感”，让用户知道答案来自哪些原文；  
> 还有就是如何减少幻觉，所以在回答生成时我会强调只能基于检索上下文回答，如果上下文不足就明确说明信息不足。

### 14.4 高频追问怎么答

#### Q1：为什么要切块？

你可以答：

> 因为原始文档通常比较长，如果整篇去做 embedding，语义会被摊薄，检索定位也不准。切块后，每个向量对应的是更局部、更聚焦的内容，召回相关片段会更稳定。

#### Q2：为什么要做 overlap？

> 因为一句完整的话可能刚好落在 chunk 边界附近，如果完全硬切，语义会断掉。保留一部分 overlap，可以让前后 chunk 共享一点上下文，减少信息割裂。

#### Q3：你是怎么减少幻觉的？

> 主要有两个手段：第一，先检索再回答，回答尽量建立在检索到的上下文之上；第二，在 prompt 里明确要求模型只能基于给定上下文回答，如果信息不足要直接说不足，而不是编造。

#### Q4：为什么要返回引用来源？

> 因为这类文档问答系统如果只给答案，不给证据，用户很难判断可信度。返回引用片段后，用户可以快速核对答案依据，也方便后续做可解释性展示。

#### Q5：为什么当前版本没有直接上 FAISS / Chroma？

> 因为我这个阶段先想把工程骨架和主链路跑通，所以先用了一个更轻量的本地 JSON 向量存储实现，方便理解和演示。后续如果继续做性能和规模优化，再替换成 FAISS 或 Chroma 会更自然。

#### Q6：如果继续做下去，你会优先升级什么？

> 我会优先做三件事：第一，接入真实 embedding 和 chat 模型；第二，把向量存储换成 FAISS 或 Chroma；第三，增加文档删除、增量更新和按元数据过滤能力，让它更接近真实可用系统。

### 14.5 一个更像“实习生表达”的收尾句

> 这个项目对我最大的价值不是只把接口写出来，而是让我把 RAG 的完整链路从文档解析、切块、检索到回答生成都亲手串起来了，所以后面如果继续做 AI 应用开发，我会更容易定位每一层该怎么优化。

---

## 15. 学习版源码导读

如果你想按“最省时间、最容易理解”的顺序读源码，建议直接看：

- `docs/learning_guide.md`
- `docs/study_checklist.md`
- `docs/interview_qa_cheatsheet.md`
- `docs/mock_interview_20_questions.md`

这份导读里已经按顺序给你整理好了：

- 先看哪个文件
- 每个文件先看哪几行
- 看完后你应该能回答什么问题

另外两份配套资料分别适合：

- `docs/study_checklist.md`：按第 1 天 / 第 2 天 / 第 3 天推进学习
- `docs/interview_qa_cheatsheet.md`：临近面试时快速复习项目问答
- `docs/mock_interview_20_questions.md`：按真实面试节奏练“连续追问”
