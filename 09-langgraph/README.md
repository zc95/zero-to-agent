# LangGraph 工作流

用 LangGraph 编排多步任务。从状态、节点和边开始，再练习条件路由和循环，用检查点实现人工确认与断点恢复，最后比较单 Agent 与多 Agent 的效果和成本。

## 基本概念

- **状态** 工作流里各步骤共享的数据。
- **节点** 执行某一步工作的函数，可以返回需要更新的状态字段。
- **边** 决定执行完一个节点后，接下来运行哪个节点。
- **条件路由** 在节点完成后根据当前状态选择下一步，也可以回到前面的节点。

## 练习

- [01 · 状态、节点和边](01-状态节点和边.py) 注册两个节点并按顺序运行。
- [02 · 条件路由](02-条件路由.py) 根据是否查到任务选择下一步。
- [03 · 循环](03-循环.py) 依次尝试候选任务，找到或耗尽后结束。
- [04 · 检查点和人工确认](04-检查点和人工确认.py) 在当前 Python 进程内暂停和恢复。
- [05 · 持久化检查点](05-持久化检查点.py) 将状态保存在 SQLite，重启后用同一个 `thread_id` 恢复。
- [06 · 单 Agent 基线](06-单Agent基线.py) 观察工具调用与模型响应。
- [07 · 多 Agent 协作与对比](07-多Agent协作与对比.py) 用同一个模型、工具和问题比较回答、响应次数、Token 与耗时。

## 运行

前 5 节无需模型密钥。在仓库根目录执行以下命令，首次运行第 5 节会在当前目录创建 `langgraph-checkpoints.sqlite`，保存检查点后退出。再次运行同一脚本，输入 `y` 确认或直接回车拒绝。流程结束后再运行会读取最终状态。

```sh
.venv/bin/python -m pip install langgraph langgraph-checkpoint-sqlite
.venv/bin/python '09-langgraph/05-持久化检查点.py'
```

第 6、7 节调用 DeepSeek API，沿用 [LangChain 章节的模型配置](../07-agent-langchain/config/README.md)。运行 `.venv/bin/python '09-langgraph/07-多Agent协作与对比.py'` 可重新比较两种方案，耗时和 Token 数随响应变化。

实测中，两种方案都查到了「学习 LangGraph」。单 Agent 返回 2 次模型响应，报告 796 Token，耗时 1.44 秒。查询 Agent 加整理 Agent 返回 3 次模型响应，报告 933 Token，耗时 2.14 秒。

## 参考文档

- [LangGraph 快速入门](https://docs.langchain.com/oss/python/langgraph/quickstart)
- [LangGraph Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api)
