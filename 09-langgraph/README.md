# LangGraph 工作流

用 LangGraph 编排多步任务。从状态、节点和边开始，再练习条件路由和循环，用检查点实现人工确认与断点恢复，最后比较单 Agent 与多 Agent 的效果和成本。

## 基本概念

- **状态** 工作流里各步骤共享的数据。
- **节点** 执行某一步工作的函数，可以返回需要更新的状态字段。
- **边** 决定执行完一个节点后，接下来运行哪个节点。

## 参考文档

- [LangGraph 快速入门](https://docs.langchain.com/oss/python/langgraph/quickstart)
- [LangGraph Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api)
