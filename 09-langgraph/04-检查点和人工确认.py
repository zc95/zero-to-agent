"""查询任务后暂停，等用户确认再整理结果。"""

# 在仓库根目录运行：.venv/bin/python '09-langgraph/04-检查点和人工确认.py'

# TypedDict 声明字典字段，NotRequired 标记启动时可以省略的字段。
from typing import NotRequired, TypedDict

# InMemorySaver 把检查点保存在当前 Python 进程的内存里。
from langgraph.checkpoint.memory import InMemorySaver

# StateGraph 用来搭建工作流。START 和 END 分别标记入口和出口。
from langgraph.graph import END, START, StateGraph

# interrupt 暂停工作流，Command 把确认结果带回暂停的节点。
from langgraph.types import Command, interrupt


class TaskState(TypedDict):
    # 启动时传入要查询的任务编号。
    task_id: int
    # 查询节点写入任务标题。
    title: NotRequired[str]
    # 人工确认后写入整理结果或取消提示。
    result: NotRequired[str]


# 沿用前面练习的模拟任务库，本节固定查询任务 7。
tasks = {7: "学习 LangGraph"}


def query_task(current_data: TaskState) -> dict[str, str]:
    """按任务编号查询标题。"""
    task_id = current_data["task_id"]
    title = tasks[task_id]
    print(f"查询任务：{task_id}")
    return {"title": title}


def confirm_and_format(current_data: TaskState) -> dict[str, str]:
    """等待人工确认，再决定是否整理标题。"""
    task_id = current_data["task_id"]
    title = current_data["title"]

    # 第一次执行到这里会暂停，恢复时 interrupt() 返回用户的选择。
    approved = interrupt(f"要整理任务 {task_id}「{title}」吗？")
    if approved:
        return {"result": f"任务 {task_id}：{title}"}
    return {"result": "已取消整理"}


builder = StateGraph(TaskState)
builder.add_node("query_task", query_task)
builder.add_node("confirm_and_format", confirm_and_format)
builder.add_edge(START, "query_task")
builder.add_edge("query_task", "confirm_and_format")
builder.add_edge("confirm_and_format", END)

# 编译时传入检查点保存器，让工作流能保存状态和执行进度。
workflow = builder.compile(checkpointer=InMemorySaver())

if __name__ == "__main__":
    # 首次运行和恢复使用同一个 thread_id，才能找到同一份执行记录。
    config = {"configurable": {"thread_id": "task-7-demo"}}
    paused_state = workflow.invoke({"task_id": 7}, config=config)

    # 读取暂停时保存的状态和待执行节点。
    snapshot = workflow.get_state(config)
    print("暂停时的状态：", snapshot.values)
    print("待执行的节点：", snapshot.next)

    # 从暂停结果里取出问题，在终端接收确认。
    question = paused_state["__interrupt__"][0].value
    answer = input(f"{question} [y/N] ")
    approved = answer.strip().lower() == "y"

    # 把用户的选择传回暂停节点，继续运行到结束。
    final_state = workflow.invoke(Command(resume=approved), config=config)
    print("最终状态：", final_state)

# 运行结果：恢复时沿用已保存的标题，输入 y 整理任务，输入 n 取消整理。
