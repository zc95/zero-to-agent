"""同一套消息可以交给固定策略或 DeepSeek。"""

# json 解析模型提出的操作。
import json
# getenv 读取环境变量。
from os import getenv
# Path 定位根目录配置。
from pathlib import Path


def offline(messages, timeout, max_tokens):
    # 仅模拟“先查后写”。决策只能看到消息，不能直接访问数据库。
    state = json.loads(messages[-1]["content"])
    tool = "query_task" if state["task"] is None else "complete_task"
    # None 表示固定策略没有调用模型，不统计 Token 用量。
    return {"tool": tool, "task_id": state["target"]}, None


def build_decider(live):
    if not live:
        return offline

    # load_dotenv 只在显式指定 --live 时加载配置。
    from dotenv import load_dotenv
    # ChatDeepSeek 沿用第 9 章的客户端。
    from langchain_deepseek import ChatDeepSeek

    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
    if not getenv("DEEPSEEK_API_KEY"):
        raise SystemExit("请先在根目录 .env 配置 DEEPSEEK_API_KEY。")

    def decide(messages, timeout, max_tokens):
        # 每轮使用剩余时间作为请求超时，关闭客户端自动重试。
        model = ChatDeepSeek(
            model=getenv("DEEPSEEK_MODEL", "deepseek-flash"),
            timeout=timeout,
            max_retries=0,
            max_tokens=max_tokens,
        )
        response = model.invoke(messages)
        usage = response.usage_metadata or {}
        try:
            call = json.loads(response.content)
        except (json.JSONDecodeError, TypeError):
            # 格式错误也要计费，保留用量并交给权限检查处理。
            call = {}
        return call, usage.get("total_tokens")

    # 真实请求如果缺少用量，停止后续调用。
    decide.requires_usage = True
    return decide
