# Agent 开发与 LangChain

本章学习 ReAct 的思路，先用 Python 实现模型决策、工具调用和结果回传的循环，再处理工具异常与停止条件；之后使用 LangChain 构建能够调用工具并管理多轮对话的 Agent，并练习用固定样例、日志、耗时和 Token 用量观察运行效果。

运行前的配置步骤见 [模型配置](config/)。

## 基本概念

- **Agent** 使用模型处理任务，并根据需要通过程序调用工具、获取结果，再决定下一步的应用。
- **ReAct** 将推理与行动结合，根据行动结果决定是否继续的思路。
- **LangChain** 提供模型、工具和 Agent 等组件的应用开发框架。

## 参考文档

- [ReAct 论文](https://arxiv.org/abs/2210.03629)
- [LangChain 概览](https://docs.langchain.com/oss/python/langchain/overview)
- [LangChain Agent](https://docs.langchain.com/oss/python/langchain/agents)
- [LangChain 工具](https://docs.langchain.com/oss/python/langchain/tools)
- [LangChain 短期记忆](https://docs.langchain.com/oss/python/langchain/short-term-memory)
- [ChatDeepSeek](https://docs.langchain.com/oss/python/integrations/chat/deepseek)
- [LangChain Token 用量](https://docs.langchain.com/oss/python/langchain/models#token-usage)
