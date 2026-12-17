"""用同一个模型、工具和问题比较单 Agent 与多 Agent。"""

# perf_counter 用来比较两条流程各自的运行耗时。
from time import perf_counter
# TypedDict 声明状态字段，NotRequired 标记处理中才会写入的字段。
from typing import NotRequired, TypedDict

# create_agent 创建单 Agent、查询 Agent 和整理 Agent。
from langchain.agents import create_agent
# AIMessage 用于统计模型用量，ToolMessage 用于读取查询工具的实际结果。
from langchain_core.messages import AIMessage, BaseMessage, ToolMessage
# StateGraph 用图连接两个 Agent，START 和 END 标记入口和出口。
from langgraph.graph import END, START, StateGraph
# 模型配置、查询工具和问题与第 6 节共用。
from task_agent import QUESTION, build_model, query_task


class ComparisonState(TypedDict):
    # 输入的自然语言问题。
    question: str
    # 查询 Agent 从工具拿到的原始结果。
    evidence: NotRequired[str]
    # 两个 Agent 的消息分别保存，便于核对模型用量。
    lookup_messages: NotRequired[list[BaseMessage]]
    writer_messages: NotRequired[list[BaseMessage]]


def print_run(label: str, messages: list[BaseMessage], elapsed: float) -> None:
    model_responses = 0
    reported_responses = 0
    total_tokens = 0
    for message in messages:
        if not isinstance(message, AIMessage):
            continue
        model_responses += 1
        if message.usage_metadata is not None:
            reported_responses += 1
            total_tokens += message.usage_metadata["total_tokens"]

    print(f"{label}：{model_responses} 次模型响应，耗时 {elapsed:.2f} 秒")
    print(f"已报告用量：{total_tokens} Token（{reported_responses}/{model_responses} 次响应）")
    print(f"回答：{messages[-1].text}")


def main() -> None:
    model = build_model()
    single_agent = create_agent(model=model, tools=[query_task])
    lookup_agent = create_agent(
        model=model,
        tools=[query_task],
        system_prompt="按问题中的任务编号调用查询工具一次。收到工具结果后简短结束。",
    )
    writer_agent = create_agent(
        model=model,
        tools=[],
        system_prompt="只根据给出的查询结果，用一句话回答原问题。",
    )

    def lookup(current_data: ComparisonState) -> dict:
        messages = [{"role": "user", "content": current_data["question"]}]
        result = lookup_agent.invoke({"messages": messages})
        # 把原始工具结果交给整理 Agent，避免把查询 Agent 的转述当作证据。
        for message in reversed(result["messages"]):
            if isinstance(message, ToolMessage) and message.name == "query_task":
                return {"evidence": message.text, "lookup_messages": result["messages"]}
        raise RuntimeError("查询 Agent 没有调用任务查询工具。")

    def write(current_data: ComparisonState) -> dict:
        prompt = f"原问题：{current_data['question']}\n查询结果：{current_data['evidence']}"
        result = writer_agent.invoke({"messages": [{"role": "user", "content": prompt}]})
        return {"writer_messages": result["messages"]}

    builder = StateGraph(ComparisonState)
    builder.add_node("lookup", lookup)
    builder.add_node("write", write)
    builder.add_edge(START, "lookup")
    builder.add_edge("lookup", "write")
    builder.add_edge("write", END)
    multi_agent = builder.compile()

    started_at = perf_counter()
    single_result = single_agent.invoke({"messages": [{"role": "user", "content": QUESTION}]})
    print_run("单 Agent", single_result["messages"], perf_counter() - started_at)

    started_at = perf_counter()
    multi_result = multi_agent.invoke({"question": QUESTION})
    multi_messages = multi_result["lookup_messages"] + multi_result["writer_messages"]
    print_run("多 Agent", multi_messages, perf_counter() - started_at)


if __name__ == "__main__":
    main()
