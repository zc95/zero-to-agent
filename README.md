# 从零开始学 AI Agent

从 Python 入门到 AI Agent 开发，记录学习路线、练习和代码示例。涵盖 PostgreSQL、FastAPI、LLM、RAG、LangChain 和 LangGraph。

## 章节入口

- [Codex 笔记](00-codex/codex.md)
- [Python](01-python/)
- [SQL](02-sql/)
- [PostgreSQL](03-postgresql/)
- [FastAPI](04-fastapi/)
- [模型 API](05-model-api/)

## Python 环境

在仓库根目录运行一次 `python3.13 -m venv .venv` 创建共享虚拟环境。各章的 Python 练习使用 `.venv/bin/python`，FastAPI 练习使用 `.venv/bin/fastapi`。各章节所需依赖及运行方式见章节 README 或相关练习文件。

## 学习规划

### Python 基础

- [x] 第 1 章「课前甜点」笔记
- [x] 第 2 章「使用 Python 的解释器」笔记与示例
- [x] 第 3 章「Python 速览」示例与测试（33/33）
- [x] 第 4 章控制流与函数（官方示例、章末测试题与解析已归档）
- [x] 第 5 章数据结构（重点示例与测试已归档）
- [x] 第 6 章模块（重点示例与测试已归档）
- [x] 第 7 章输入与输出（重点示例与测试已归档）
- [x] 第 8 章错误和异常（重点示例与测试已归档）
- [x] 第 9 章类（基础小节与测试已归档）
- [x] 第 12 章虚拟环境和包（重点示例与测试已归档）

### SQL

- [x] PostgreSQL 建库建表、主键与外键、增删改查
- [x] SQL 筛选、排序分页、`JOIN` 与分组聚合
- [x] 事务、提交与回滚
- [x] 索引与执行计划，用 `EXPLAIN` 对比建索引前后的查询方式

### PostgreSQL

- [x] Psycopg 3 连接数据库、参数化查询、新增与更新任务、验证事务回滚
- [x] SQLAlchemy 2.0 建立 ORM 映射，按主键查询任务
- [x] SQLAlchemy ORM 增删改查任务
- [x] SQLAlchemy ORM 筛选待办任务并分页
- [x] SQLAlchemy ORM 内联表和左联表，查询任务及分类名称
- [x] SQLAlchemy ORM 按完成状态分组，并用左联表统计各分类的任务数
- [x] SQLAlchemy ORM 定义任务与分类的模型关系，读取关联对象
- [x] SQLAlchemy ORM 管理事务，验证多条写入一起回滚

### FastAPI

- [x] FastAPI 启动本地服务，从 PostgreSQL 查询任务并返回 JSON
- [x] FastAPI 校验新增任务的请求体，写入 PostgreSQL 后查询验证
- [x] FastAPI 按编号查询详情、按完成状态筛选列表并处理错误响应
- [x] FastAPI 更新任务完成状态并查询验证
- [x] FastAPI 删除任务，验证 `204` 响应和删除后的查询结果

### 大模型 API 与提示词

- [x] 发出第一次模型 API 请求并读取文本回复，修改输入并观察结果
- [x] 使用消息角色与消息列表调用模型
- [x] 用消息列表保存历史并实现多轮对话
- [x] 读取技术文档并用消息列表发给模型总结
- [x] 设置模型请求超时并处理异常，模拟观察自动重试
- [x] 查看模型请求的 Token 用量，理解上下文窗口
- [ ] Transformer 与自注意力基础
- [ ] 提示词（Prompt）设计与样例评测
- [ ] 为模型调用函数添加参数与返回值类型标注

### 工具调用与结构化输出

- [ ] 工具调用（Function Calling）：定义工具、校验参数、执行调用与回传结果
- [ ] 用 JSON Schema 定义结构化输出，用 Pydantic 校验结果

### Agent 开发与 LangChain

- [ ] 用 Python 实现 ReAct 循环，处理工具异常与停止条件
- [ ] 用 LangChain 构建能调用工具的 Agent，管理多轮对话历史
- [ ] 追踪调用过程，用固定样例检查工具选择与参数

### 知识库与检索增强生成（RAG）

- [ ] 文档解析、切分与向量嵌入
- [ ] 从 Pinecone、Milvus、Weaviate 中选一种，练习向量入库与相似度检索
- [ ] 用固定评测集检查检索召回、引用准确性与证据不足时的表现
- [ ] 用 FastAPI 提供问答接口，返回答案与来源
- [ ] 将知识库检索接入 Agent

### MCP 工具接入

- [ ] 用 MCP 服务端封装检索工具，再用客户端调用

### LangGraph 工作流

- [ ] 用状态、节点、边与条件路由编排多步任务
- [ ] 用检查点保存运行状态，实现人工确认（HITL）与断点恢复

### 项目测试与部署

- [ ] 完成技术文档问答助手，回答时引用原文，证据不足时明确提示
- [ ] 用 pytest 和固定评测集检查正常回答、证据不足和工具失败，用 `logging` 记录执行过程
- [ ] 练习 `async` / `await` 与异步生成器，用 SSE 展示运行进度与结果
- [ ] 锁定依赖版本，提供 Docker 部署和使用文档

### 进阶选学

- [ ] RAG 混合检索与重排
- [ ] 多 Agent 协作
- [ ] LoRA 微调与效果评估
