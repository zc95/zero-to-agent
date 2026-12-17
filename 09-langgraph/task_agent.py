"""单 Agent 和多 Agent 共用的模型、问题与工具。"""

# getenv 读取模型环境变量。
from os import getenv
# Path 定位仓库目录。
from pathlib import Path

# load_dotenv 载入仓库根目录的 .env。
from dotenv import load_dotenv
# tool 将普通函数注册成 LangChain 工具。
from langchain.tools import tool
# ChatDeepSeek 连接两个练习使用的同一个模型。
from langchain_deepseek import ChatDeepSeek


QUESTION = "帮我查任务 7，并用一句话告诉我结果。"
tasks = {7: "学习 LangGraph"}


@tool
def query_task(task_id: int) -> str:
    """按任务编号查询任务标题，查不到时返回任务不存在。"""
    print(f"执行工具 query_task，任务编号：{task_id}")
    title = tasks.get(task_id)
    if title is None:
        return f"任务 {task_id} 不存在"
    return title


def build_model() -> ChatDeepSeek:
    repository_root = Path(__file__).resolve().parent.parent
    load_dotenv(repository_root / ".env")
    if not getenv("DEEPSEEK_API_KEY"):
        raise SystemExit("请在根目录的 .env 配置 DEEPSEEK_API_KEY。")

    return ChatDeepSeek(model=getenv("DEEPSEEK_MODEL", "deepseek-flash"))
