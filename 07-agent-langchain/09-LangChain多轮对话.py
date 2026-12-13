"""让 LangChain Agent 在同一会话中接着上一轮回答。"""

# 运行前的依赖和密钥配置见 07-agent-langchain/config/README.md。
# 在仓库根目录运行：.venv/bin/python '07-agent-langchain/09-LangChain多轮对话.py'
# 本例会调用模型 API，按实际用量计费；任务数据是本地模拟数据。
# 流程：查询任务 7 的状态 → 保存会话历史 → 省略任务编号并追问标题。

# create_agent：创建负责组织模型和工具调用的 Agent。
from langchain.agents import create_agent
# tool：把 Python 函数标记为 LangChain 工具。
from langchain.tools import tool
# ChatDeepSeek：创建 DeepSeek 模型对象。
from langchain_deepseek import ChatDeepSeek
# InMemorySaver：将 Agent 的会话状态临时保存在程序内存中。
from langgraph.checkpoint.memory import InMemorySaver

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

# checkpointer 用于保存和恢复 Agent 的状态，本例关注其中的对话消息。
# InMemorySaver 只在当前程序运行期间保存数据，重新运行脚本会开启新的历史。
agent = create_agent(model=llm, tools=[get_task_status], checkpointer=InMemorySaver())

# thread_id 是会话编号。两次调用使用相同编号，Agent 就能接续同一份历史。
thread_config = {"configurable": {"thread_id": "task-demo"}}

# 第一轮明确给出任务编号；查询工具会返回任务标题和完成状态。
first_question = "请查询任务 7 是否完成，只回答完成状态。"
print("第一轮问题：", first_question)
# invoke() 执行本轮对话。config 指定会话编号，Agent 会据此读取和保存历史。
first_result = agent.invoke(
    {"messages": [{"role": "user", "content": first_question}]},
    config=thread_config,
)
# [-1] 取消息列表的最后一条，content 是这条消息的内容。
print("第一轮回答：", first_result["messages"][-1].content)

# 第二轮只传新问题。Agent 用同一个 thread_id 找回之前的消息和工具结果。
second_question = "那它叫什么？请只回答任务标题。"
print("第二轮问题：", second_question)
second_result = agent.invoke(
    {"messages": [{"role": "user", "content": second_question}]},
    config=thread_config,
)
print("第二轮回答：", second_result["messages"][-1].content)

# 练习结论：同一会话中，第二轮没有再传任务编号，模型仍答出了任务 7 的标题。
