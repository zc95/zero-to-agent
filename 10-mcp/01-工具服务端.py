"""通过 MCP 暴露任务查询和学习资料检索工具。"""

# FastMCP 根据函数参数和说明公布 MCP 工具。
from mcp.server.fastmcp import FastMCP


server = FastMCP("学习资料工具")
tasks = {7: "学习 LangGraph"}

# 小型资料集，按来源整理要点，方便观察工具返回值。
notes = (
    {"source": "09-langgraph/README.md / 基本概念", "text": "条件路由在节点完成后根据当前状态选择下一步。"},
    {"source": "09-langgraph/README.md / 练习", "text": "SQLite 检查点可以在脚本退出后保留状态，再用同一个 thread_id 恢复。"},
    {"source": "08-rag/README.md", "text": "RAG 先检索相关片段，再用片段作为证据回答并保留引用。"},
)


@server.tool()
def query_task(task_id: int) -> dict[str, int | str | None]:
    """按任务编号查询标题。"""
    return {"task_id": task_id, "title": tasks.get(task_id)}


@server.tool()
def search_notes(keyword: str) -> dict[str, list[dict[str, str]]]:
    """按一个关键词检索学习笔记，例如检查点、条件路由或 RAG。"""
    keyword = keyword.strip().casefold()
    hits = []
    for note in notes:
        if keyword and keyword in note["text"].casefold():
            hits.append(note)
    return {"hits": hits}


if __name__ == "__main__":
    # 客户端启动这个子进程，并通过标准输入输出交换 MCP 消息。
    server.run(transport="stdio")
