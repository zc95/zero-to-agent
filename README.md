# 从零开始学 AI Agent

从 Python 入门到 AI Agent 开发，记录学习路线、练习和代码示例。涵盖 PostgreSQL、FastAPI、LLM、RAG、LangChain、LangGraph、MCP、Harness Engineering、异步流式输出、Agent 记忆和 Skills。

## AmberGlow · 朝霞、晚霞与火烧云预测 Agent

从「今晚周边哪里适合拍晚霞？」这个问题出发，串起摄影知识检索、预报工具调用、流式回答和地图定位。

- **GitHub 源码仓库**　<https://github.com/zc95/amberglow-agent>（前端、后端、知识库和部署配置）
- **本仓库**　[项目实战路线](15-project-practice/README.md)（11 章，已完成 43 / 43 节）

## 章节入口

- [Codex 笔记](00-codex/)
- [Python](01-python/)
- [SQL](02-sql/)
- [PostgreSQL](03-postgresql/)
- [FastAPI](04-fastapi/)
- [模型 API](05-model-api/)
- [结构化输出与工具调用](06-tool-calling/)
- [Agent 开发与 LangChain](07-agent-langchain/)
- [知识库与检索增强生成（RAG）](08-rag/)
- [LangGraph 工作流](09-langgraph/)
- [MCP 工具接入](10-mcp/)
- [Harness Engineering](11-harness-engineering/)
- [异步编程与流式输出](12-async-streaming/)
- [Agent 记忆](13-agent-memory/)
- [Agent Skills 与任务规划](14-agent-skills/)
- **AmberGlow · 朝霞、晚霞与火烧云预测 Agent**　[实战路线](15-project-practice/)
  - GitHub 源码仓库　<https://github.com/zc95/amberglow-agent>

## Python 环境

每个 Python 项目使用独立的虚拟环境，避免不同项目依赖的包版本互相影响。本仓库各章共用一个 `.venv`，AmberGlow 在自己的仓库中单独安装依赖。

在仓库根目录执行以下命令，创建虚拟环境并运行一个只依赖 Python 标准库的并发示例。命令适用于 macOS 和 Linux。

```sh
python3.13 -m venv .venv
.venv/bin/python '12-async-streaming/01-协程与并发.py'
```

按章节安装依赖。数据库练习从[创建练习库](02-sql/)开始，模型调用先完成[密钥配置](05-model-api/config/)，调用 DeepSeek API 会产生费用。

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
- [x] 设置模型请求超时，关闭 SDK 自动重试并处理单次请求的超时异常
- [x] 查看模型请求的 Token 用量，理解上下文窗口
- [x] 理解 Transformer 和自注意力的用途，了解模型生成文字的过程
- [x] 设计提示词（Prompt），用固定样例对比背景、输出要求和示例并记录结果
- [x] 截断多轮历史，保留系统消息和最近对话
- [x] 用摘要保留早期对话信息，并与近期对话一起发送
- [x] 用关键词选择文档段落并交给模型回答
- [x] 练习按字符数和空行切分文档，了解长文本上下文组织
- [x] 为模型调用函数添加参数与返回值类型标注

### 工具调用与结构化输出

- [x] 解析 JSON 结果，了解格式错误时的异常
- [x] 使用 Pydantic 验证 JSON 中的任务字段和类型
- [x] 用 JSON Schema 定义结构化输出，用 Pydantic 校验模型结果
- [x] 定义工具及参数，观察模型提出的工具调用
- [x] 工具调用（Function Calling）：校验参数、执行工具并回传结果
- [x] 将工具查询成功或未找到任务的结果返回模型
- [x] 捕获工具连接异常，并把失败信息返回模型
- [x] 在执行删除工具前获取用户确认
- [x] 结合模型工具调用和用户确认，由程序展示删除结果
- [x] 练习工具超时

### Agent 开发与 LangChain

- [x] 理解 ReAct 的思路，用 Python 实现模型决策、工具调用与结果回传的循环
- [x] 练习 Agent 循环的正常结束与次数上限
- [x] 处理 Agent 循环中的工具异常
- [x] 用 LangChain 接入 DeepSeek 并发送模型请求
- [x] 用 LangChain 构建能调用工具的 Agent
- [x] 对比不同工具描述下模型提出的工具调用与参数
- [x] 用 LangChain 管理 Agent 的多轮对话历史
- [x] 用固定样例检查工具选择和参数
- [x] 用日志记录调用过程、耗时与 Token 用量

### 知识库与检索增强生成（RAG）

- [x] 对比固定关键词匹配和向量检索，观察问题改写后的段落排序
- [x] 读取 README 并按标题切分，保留文件名和小节标题
- [x] 将文档片段转成向量，使用一种向量检索工具完成入库和查询
- [x] 将检索片段交给模型，验证回答引用与资料不足时的提示
- [x] 用固定问题集检查检索召回、回答引用和证据不足时的表现
- [x] 对比关键词、向量和混合检索的前三名命中情况
- [x] 练习重排并对比检索效果
- [x] 用同一个文档 ID 更新索引并验证检索结果
- [x] 练习切分过长的文档小节
- [x] 将知识库检索接入 Agent

### LangGraph 工作流

- [x] 用状态、节点、边、条件路由和循环编排多步任务
- [x] 用内存和 SQLite 检查点实现人工确认（HITL）与跨进程恢复
- [x] 练习任务拆分和多 Agent 角色协作，对比单 Agent 的回答、耗时与 Token 用量

### MCP 工具接入

- [x] 用 MCP 服务端暴露工具，由客户端发现和调用
- [x] 用 MCP 封装带来源的检索工具，接入客户端和 Agent

### Harness Engineering

- [x] 理解 Harness 的职责，搭建基础 Agent 决策与执行循环
- [x] 根据任务状态选择规则，在字符预算内保留关键上下文和最近的完整交互
- [x] 校验工具权限和参数，处理写入超时，回读业务状态后决定是否重试
- [x] 控制模型轮次、工具次数、模拟 Token 预算与超时，按运行编号追踪事件并分析耗时
- [x] 用 SQLite 保存任务进度，在独立 Python 进程中恢复执行并验证幂等写入
- [x] 用固定样例检查权限、工具故障和进度恢复，对比回读核验前后的结果
- [x] 在同一套 Agent 执行流程中切换固定策略和 DeepSeek 模型

### 异步编程与流式输出

- [x] 用 `async` 和 `await` 编写协程，对比串行与并发查询的耗时
- [x] 限制同时执行的任务数，练习超时取消和资源清理
- [x] 用异步生成器逐段返回内容，通过 FastAPI 和 SSE 向前端发送进度与结果
- [x] 检查流式事件顺序，区分请求参数错误和传输过程中的业务失败

### Agent 记忆

- [x] 按用户和会话隔离对话记录，保留最近的消息
- [x] 区分临时要求与长期偏好，用 SQLite 保存偏好并在新会话中召回
- [x] 结合语义记忆和情景记忆组织回答，用最新查询结果核实任务状态
- [x] 更新和删除用户记忆，检查其他用户的数据是否受影响

### Agent Skills 与任务规划

- [x] 理解 Skills 与 MCP 工具的分工，按需加载 `SKILL.md` 和参考资料
- [x] 根据请求规划查询步骤，目标不存在时提前停止
- [x] 模拟工具结果中的提示词注入，校验工具权限、任务范围和执行顺序
- [x] 复用同一套执行规则，支持固定计划和 DeepSeek 生成的计划

### 实战项目

**AmberGlow · 朝霞、晚霞与火烧云预测 Agent**

**GitHub 源码仓库**　<https://github.com/zc95/amberglow-agent>

- [x] 验证天气数据分来源回退、跨日刷新、流式读数核对、连续追问和遗忘确认，覆盖跨场景版本冲突与并发写入。复测 24 道摄影知识检索题。
- [x] 已在本机 Docker 环境完成自签 HTTPS 验收，移动端使用 Chromium 模拟。详见[实战验收记录](15-project-practice/README.md#114-部署复查清单)与[公网部署进度](15-project-practice/部署实录.md)。
