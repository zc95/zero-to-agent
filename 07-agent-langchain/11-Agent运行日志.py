"""记录 Agent 的工具调用、运行耗时和模型 Token 用量。"""

# 运行前的依赖和密钥配置见 07-agent-langchain/config/README.md。
# 在仓库根目录运行：.venv/bin/python '07-agent-langchain/11-Agent运行日志.py'
# 本例会调用模型 API，按实际用量计费；任务数据是本地模拟数据。
# 流程：开始计时 → 运行 Agent 并记录工具调用 → 打印耗时和 Token 用量。

# logging：Python 标准库，用来按级别输出运行日志。
import logging
# perf_counter：读取用于测量耗时的计数器，两次读数相减得到秒数。
from time import perf_counter

# create_agent：创建负责组织模型和工具调用的 Agent。
from langchain.agents import create_agent
# tool：把 Python 函数标记为 LangChain 工具。
from langchain.tools import tool
# AIMessage：代表模型产生的消息，可以读取该次响应的 Token 用量。
from langchain_core.messages import AIMessage
# ChatDeepSeek：创建 DeepSeek 模型对象。
from langchain_deepseek import ChatDeepSeek

# api_key：已配置的密钥；model：模型名称，这里用 model_name 作为别名。
from config.deepseek import api_key, model as model_name

# INFO 级别用于显示正常运行的记录，format 决定每条日志的显示样式。
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
# 使用单独的 logger 来记录本练习的运行信息。
logger = logging.getLogger(__name__)

# 模拟任务数据，不连接真实数据库。
tasks = {7: {"title": "学习 Python", "done": False}}


# @tool 是装饰器：让 LangChain 把下面的函数作为工具使用。
@tool
def get_task_status(task_id: int) -> dict:
    """根据任务编号查询任务标题和完成状态。"""
    # 当程序实际执行工具时，记录工具名和参数。%s 会替换为 task_id 的值。
    logger.info("执行工具 get_task_status，task_id=%s", task_id)
    task = tasks.get(task_id)
    if task is None:
        return {"error": "未找到该任务"}
    return {"task_id": task_id, "title": task["title"], "done": task["done"]}


# 创建 DeepSeek 模型对象，和上一节一样。
llm = ChatDeepSeek(model=model_name, api_key=api_key)

# 创建 Agent：传入模型对象和可用工具列表。
# Agent 会组织模型请求、工具执行和结果回传，不需要我们手写循环。
agent = create_agent(model=llm, tools=[get_task_status])

# messages 是消息列表；user 表示用户，content 是用户提出的问题。
messages = [{"role": "user", "content": "请查询编号为 7 的任务是否完成，并用纯文本回答。"}]

# invoke() 可能包含多次模型请求和工具执行，计时覆盖整个过程。
started_at = perf_counter()
result = agent.invoke({"messages": messages})
# 当前计时读数减去开始读数，得到整个 Agent 调用经历的秒数。
elapsed_seconds = perf_counter() - started_at
logger.info("Agent 总耗时 %.2f 秒", elapsed_seconds)

model_calls = 0
reported_calls = 0
total_tokens = 0

for message in result["messages"]:
    # 只统计模型消息。用户消息和工具结果也在列表里，但没有独立的模型用量。
    # isinstance() 检查对象的类型。普通用户消息和工具消息会被 continue 跳过。
    if not isinstance(message, AIMessage):
        continue

    model_calls += 1
    # usage_metadata 保存本次模型响应报告的输入、输出和总 Token 数。
    usage = message.usage_metadata
    if usage is None:
        logger.info("第 %s 次模型响应未返回 Token 用量", model_calls)
        continue

    reported_calls += 1
    # 每次只把该条模型消息报告的总用量加一次，最后得到已报告用量的合计。
    total_tokens += usage["total_tokens"]
    logger.info(
        "第 %s 次模型响应，输入 %s，输出 %s，总计 %s Token",
        model_calls,
        usage["input_tokens"],
        usage["output_tokens"],
        usage["total_tokens"],
    )

# 分开显示模型响应数和返回用量的响应数，方便看出统计是否完整。
logger.info("已报告的用量合计 %s Token（%s/%s 次响应）", total_tokens, reported_calls, model_calls)
print("模型最终回答：", result["messages"][-1].content)

# 练习结论：本次查询执行了一次工具，收到两次模型响应。
# Agent 总耗时 1.47 秒，两次响应分别报告 351 和 402 Token，合计 753 Token。
