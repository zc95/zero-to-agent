# MCP 工具接入

MCP 客户端通过协议发现并调用服务端工具。本章用 `stdio` 连接本机 Python 子进程，先直接验证工具，再把检索工具交给 Agent。

## 运行

在仓库根目录运行：

```bash
.venv/bin/python -m pip install 'mcp>=1.28,<2' 'langchain-mcp-adapters>=0.3.2,<0.4'
.venv/bin/python '10-mcp/02-客户端发现和调用工具.py'
.venv/bin/python '10-mcp/03-让Agent调用MCP检索.py'
```

客户端自动启动 `01-工具服务端.py`。第 2 节无需模型配置，第 3 节通过 DeepSeek API 发起模型请求，配置沿用 [LangChain 章节](../07-agent-langchain/config/README.md)。

## 练习

- [01 · 工具服务端](01-工具服务端.py) 暴露任务查询和带出处的关键词检索。
- [02 · 客户端发现和调用工具](02-客户端发现和调用工具.py) 验证工具发现、有命中和无命中。
- [03 · 让 Agent 调用 MCP 检索](03-让Agent调用MCP检索.py) 让模型选择检索工具，并用结果和来源回答。

参考 [MCP Python SDK 1.x](https://py.sdk.modelcontextprotocol.io/v1/) 和 [LangChain 的旧适配器迁移说明](https://docs.langchain.com/oss/python/langchain/mcp)。
