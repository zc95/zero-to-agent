"""启动本地 MCP 服务端，发现工具并观察调用结果。"""

# asyncio 运行异步客户端。
import asyncio
# sys 提供当前 Python 解释器的路径。
import sys
# Path 定位同目录下的服务端脚本。
from pathlib import Path

# ClientSession 管理 MCP 会话，StdioServerParameters 描述要启动的子进程。
from mcp import ClientSession, StdioServerParameters
# stdio_client 启动子进程并建立标准输入输出连接。
from mcp.client.stdio import stdio_client


async def call_tool(session: ClientSession, name: str, arguments: dict) -> dict:
    result = await session.call_tool(name, arguments)
    if result.isError or result.structuredContent is None:
        raise RuntimeError(f"工具 {name} 调用失败：{result.content}")
    return result.structuredContent


async def main() -> None:
    server_path = Path(__file__).with_name("01-工具服务端.py")
    params = StdioServerParameters(command=sys.executable, args=[str(server_path)])

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            for tool in tools.tools:
                print(f"发现工具：{tool.name}")

            print("任务 7：", await call_tool(session, "query_task", {"task_id": 7}))
            print("任务 99：", await call_tool(session, "query_task", {"task_id": 99}))
            print("检索检查点：", await call_tool(session, "search_notes", {"keyword": "检查点"}))
            print("检索无命中：", await call_tool(session, "search_notes", {"keyword": "火星"}))


if __name__ == "__main__":
    asyncio.run(main())
