# API 示例

这份文档给你一个“最小调用手册”。

在运行这些命令之前，请先确保服务已经启动：

```bash
uvicorn app.main:app --reload
```

默认地址是：`http://127.0.0.1:8000`

---

## 1. 健康检查

用途：快速确认后端有没有正常启动。

```bash
curl http://127.0.0.1:8000/api/v1/health
```

你会看到类似返回：

```json
{
  "status": "ok",
  "project": "JobDoc-RAG",
  "version": "0.1.0",
  "indexed_chunks": 0
}
```

---

## 2. 直接写入文本

用途：不上传文件，直接把一段文本塞进知识库，最适合调试。

```bash
curl -X POST http://127.0.0.1:8000/api/v1/documents/text ^
  -H "Content-Type: application/json" ^
  -d "{\"filename\":\"backend_jd.md\",\"content\":\"需要熟悉 Python、FastAPI、RAG 与向量检索。\"}"
```

---

## 3. 上传文档

用途：上传真实文档文件并自动建立索引。

```bash
curl -X POST http://127.0.0.1:8000/api/v1/documents/upload ^
  -F "file=@E:\\docs\\sample_jd.pdf"
```

支持的文件类型：

- `.pdf`
- `.md`
- `.txt`

---

## 4. 发起问答

用途：对已经入库的知识内容提问。

```bash
curl -X POST http://127.0.0.1:8000/api/v1/qa/ask ^
  -H "Content-Type: application/json" ^
  -d "{\"question\":\"这个岗位重点要求什么技能？\",\"top_k\":3}"
```

参数说明：

- `question`：你真正想问的问题
- `top_k`：想拿多少条相关片段参与回答

---

## 5. 推荐的调试顺序

如果你第一次运行项目，建议按下面顺序测试：

1. 先调 `/health`
2. 再调 `/documents/text`
3. 最后调 `/qa/ask`

这样最容易定位问题出在哪一步。
