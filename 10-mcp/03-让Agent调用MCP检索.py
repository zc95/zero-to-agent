"""把本地 MCP 服务端的检索工具交给 Agent。"""

# asyncio 运行异步 Agent。
import asyncio
# sys 提供当前 Python 解释器的位置。
import sys
# getenv 读取模型配置。
from os import getenv
# Path 定位 .env 和服务端脚本。
from pathlib import Path

# load_dotenv 从仓库根目录载入模型配置。
from dotenv import load_dotenv
# create_agent 把模型和 MCP 工具组成 Agent。
from langchain.agents import create_agent
# ToolMessage 记录工具实际执行的结果。
from langchain_core.messages import ToolMessage
# ChatDeepSeek 创建聊天模型。
from langchain_deepseek import ChatDeepSeek
# MultiServerMCPClient 将 MCP 工具转换成 LangChain 工具。
from langchain_mcp_adapters.client import MultiServerMCPClient


async def main() -> None:
    script_path = Path(__file__).resolve()
    load_dotenv(script_path.parent.parent / ".env")
    if not getenv("DEEPSEEK_API_KEY"):
        raise SystemExit("请在根目录的 .env 配置 DEEPSEEK_API_KEY。")

    client = MultiServerMCPClient(
        {
            "study_notes": {
                "transport": "stdio",
                "command": sys.executable,
                "args": [str(script_path.with_name("01-工具服务端.py"))],
            }
        }
    )
    tools = await client.get_tools()
    search_tools = []
    for tool in tools:
        if tool.name == "search_notes":
            search_tools.append(tool)
    if not search_tools:
        raise RuntimeError("MCP 服务端没有公布 search_notes 工具。")

    model = ChatDeepSeek(model=getenv("DEEPSEEK_MODEL", "deepseek-flash"))
    agent = create_agent(
        model=model,
        tools=search_tools,
        system_prompt="先用一个关键词检索学习笔记，再用两句话概括检索结果并标注来源。",
    )
    question = "请检索关键词「检查点」，说明脚本重启后怎样继续，并标注来源。"
    result = await agent.ainvoke({"messages": [{"role": "user", "content": question}]})

    for message in result["messages"]:
        if isinstance(message, ToolMessage):
            print(f"已调用 MCP 工具：{message.name}")
    print("Agent 回答：", result["messages"][-1].text)


if __name__ == "__main__":
    asyncio.run(main())
