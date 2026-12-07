# 结构化输出与工具调用

本章学习让模型按约定结构返回数据，使用 JSON Schema 和 Pydantic 校验结果；接着学习 Function Calling，让程序执行模型请求的工具，并处理参数、执行错误、用户确认和工具超时。

运行前的配置步骤见 [模型配置](config/)。

## 基本概念

- **结构化输出** 将结果组织为约定的字段和类型，方便程序读取和处理。
- **JSON Schema** 描述 JSON 数据应有的结构、字段和类型。
- **Pydantic** 根据 Python 类型定义模型，并在运行时验证数据。
- **工具调用（Function Calling）** 让模型提出要调用的工具和参数，程序执行工具后把结果返回模型。

## 参考文档

- [DeepSeek Responses API](https://api-docs.deepseek.com/zh-cn/api/create-response/)
- [DeepSeek 工具调用](https://api-docs.deepseek.com/zh-cn/guides/tool_calls/)
- [Python JSON 文档](https://docs.python.org/zh-cn/3.13/library/json.html)
- [JSON Schema 文档](https://json-schema.org/learn/getting-started-step-by-step)
- [Pydantic 模型](https://docs.pydantic.dev/latest/concepts/models/)
- [Python asyncio 文档](https://docs.python.org/zh-cn/3/library/asyncio-task.html)
