# 模型 API

本章用 Python 调用 DeepSeek 模型，学习请求与响应、消息格式、多轮对话、文档总结、超时处理、Token 与上下文窗口、提示词、样例评测、上下文管理和类型标注，并了解 Transformer、自注意力和模型生成文字的基础，为后续 Agent 开发打基础。

运行前的配置步骤见 [模型配置](config/)。

## 基本概念

- **模型 API** 是程序向模型发送请求并获取结果的接口。
- **类型标注** 用于说明函数参数和返回值等预期类型，可供编辑器和静态检查工具使用。
- **SDK** 是封装接口调用的开发工具包。本章使用兼容 DeepSeek API 的 OpenAI Python SDK。
- **API Key** 是调用服务时用于身份验证的密钥。
- **提示词（Prompt）** 是发送给模型的任务、问题或背景信息，也可以包含输出要求和示例。
- **样例评测** 用固定输入和检查标准比较模型输出，关键词检查结果还需要结合人工核对。
- **消息角色** 用来标明消息用途。`system` 提供行为要求，`user` 提供用户消息，`assistant` 表示模型回复。
- **响应（Response）** 是 API 返回的结果。`output_text` 提供生成的文本。
- **多轮对话** 在后续请求中携带先前的消息，让模型能够根据前文回答。
- **请求超时** 是网络请求等待超过设定限制后产生的异常。**重试** 是请求失败后再次尝试。
- **Token** 是模型处理内容时使用的单位。**上下文窗口** 是模型一次处理请求时可容纳的 Token 范围。
- **Transformer** 是处理序列数据的神经网络架构。**自注意力** 帮助模型结合序列中其他位置的信息处理当前内容。
- **对话历史管理** 可通过保留近期消息、摘要较早内容等方式控制上下文长度。
- **文档切分** 将文本分成较小部分，可以按长度或文档结构切分。

## 参考文档

- [DeepSeek 首次调用 API](https://api-docs.deepseek.com/zh-cn/)
- [DeepSeek Responses API](https://api-docs.deepseek.com/zh-cn/guides/responses_api/)
- [Transformer 与自注意力](https://developers.google.com/machine-learning/crash-course/llm/transformers?hl=zh-cn)
- [python-dotenv 文档](https://github.com/theskumar/python-dotenv)
