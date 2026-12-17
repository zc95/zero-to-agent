"""用一个 Agent 根据自然语言查询任务。"""

# 在仓库根目录运行：.venv/bin/python '09-langgraph/06-单Agent基线.py'
# 模型配置见 07-agent-langchain/config/README.md。本例调用 DeepSeek API。

# create_agent 把模型和工具组装成一个 Agent。
from langchain.agents import create_agent
# AIMessage 表示模型返回的消息，可以据此统计模型响应次数。
from langchain_core.messages import AIMessage
# 两个练习复用同一个问题、模型配置和查询工具。
from task_agent import QUESTION, build_model, query_task


if __name__ == "__main__":
    model = build_model()
    agent = create_agent(model=model, tools=[query_task])

    # 给 Agent 一句自然语言，让模型决定是否调用工具及传入什么参数。
    messages = [{"role": "user", "content": QUESTION}]
    result = agent.invoke({"messages": messages})

    model_calls = 0
    for message in result["messages"]:
        # 跳过用户消息和工具结果，只统计模型的响应。
        if not isinstance(message, AIMessage):
            continue

        model_calls += 1
        if message.tool_calls:
            for tool_call in message.tool_calls:
                print(f"第 {model_calls} 次模型响应：请求调用 {tool_call['name']}")
        else:
            print(f"第 {model_calls} 次模型响应：给出回答")

    print(f"模型响应次数：{model_calls}")

    # 消息列表的最后一条是 Agent 给用户的回答。
    print("Agent 回答：", result["messages"][-1].content)
