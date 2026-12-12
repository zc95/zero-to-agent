"""使用 LangChain 构建一个可以查询任务的 Agent。"""

# 运行前的依赖和密钥配置见 07-agent-langchain/config/README.md。
# 在仓库根目录运行：.venv/bin/python '07-agent-langchain/07-LangChain调用工具.py'
# 本例会调用模型 API，按实际用量计费；任务数据是本地模拟数据。
# 流程：创建模型和工具 → 创建 Agent → 提出问题 → Agent 组织工具调用并回答。

# create_agent：创建负责组织模型和工具调用的 Agent。
from langchain.agents import create_agent
# tool：把 Python 函数标记为 LangChain 工具。
from langchain.tools import tool
# ChatDeepSeek：创建 DeepSeek 模型对象。
from langchain_deepseek import ChatDeepSeek

# api_key：已配置的密钥；model：模型名称，这里用 model_name 作为别名。
from config.deepseek import api_key, model as model_name

# 模拟任务数据，不连接真实数据库。
tasks = {7: {"title": "学习 Python", "done": False}}


# @tool 是装饰器：让 LangChain 把下面的函数作为工具使用。
@tool
def get_task_status(task_id: int) -> dict:
    """根据任务编号查询任务标题和完成状态。"""
    # 函数内的三引号文字是工具说明，模型可以据此了解工具的用途。
    # 当 Agent 实际执行该工具时，打印编号，方便观察。
    print("程序正在查询任务：", task_id)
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

# invoke() 开始执行任务；Agent 可能多次请求模型和调用工具。
result = agent.invoke({"messages": messages})

# result["messages"] 保存本次对话；[-1] 取最后一条消息。
# content 是这条消息的内容，这里用来查看模型最终回答。
print("模型最终回答：", result["messages"][-1].content)

# 练习结论：模型选择查询工具后，Agent 执行函数并把查询结果交给模型回答。
