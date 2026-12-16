"""根据查询结果决定接下来运行哪个节点。"""

# 在仓库根目录运行：.venv/bin/python '09-langgraph/02-条件路由.py'

# TypedDict 声明字典字段，NotRequired 标记可省略的字段，Literal 限定可返回的节点名。
from typing import Literal, NotRequired, TypedDict

# StateGraph 用来搭建工作流。START 和 END 分别标记入口和出口。
from langgraph.graph import END, START, StateGraph


class TaskState(TypedDict):
    # 开始运行时传入要查询的任务编号。
    task_id: int
    # 查询节点写入标题。查不到时写入 None。
    title: NotRequired[str | None]
    # 两条分支都会写入一条给用户看的结果。
    result: NotRequired[str]


# 沿用上一节的模拟任务库，任务编号是键，标题是值。
tasks = {7: "学习 LangGraph"}


def query_task(current_data: TaskState) -> dict[str, str | None]:
    """查询任务，并把查到的标题写入状态。"""
    # 从工作流传给节点的当前数据里取出任务编号。
    task_id = current_data["task_id"]
    # 编号在字典里时取出标题，找不到时 get() 返回 None。
    title = tasks.get(task_id)
    print(f"查询任务：{task_id}")
    return {"title": title}


def route_after_query(current_data: TaskState) -> Literal["format_result", "task_not_found"]:
    """读取查询节点写入的 title，返回下一步要运行的节点名。"""
    if current_data["title"] is None:
        return "task_not_found"
    return "format_result"


def format_result(current_data: TaskState) -> dict[str, str]:
    """把查到的任务标题整理成一句话。"""
    task_id = current_data["task_id"]
    title = current_data["title"]
    print(f"整理标题：{title}")
    return {"result": f"任务 {task_id}：{title}"}


def task_not_found(current_data: TaskState) -> dict[str, str]:
    """在查不到任务时写入提示。"""
    task_id = current_data["task_id"]
    print(f"任务 {task_id} 不存在")
    return {"result": f"任务 {task_id} 不存在"}


# 注册查询节点，以及查到和查不到时分别执行的节点。
builder = StateGraph(TaskState)
builder.add_node("query_task", query_task)
builder.add_node("format_result", format_result)
builder.add_node("task_not_found", task_not_found)

# 工作流固定从查询节点开始。
builder.add_edge(START, "query_task")
# query_task 执行完后，由 route_after_query 根据查询结果选择下一个节点。
builder.add_conditional_edges("query_task", route_after_query)
# 两条路径各自写完 result 后结束。
builder.add_edge("format_result", END)
builder.add_edge("task_not_found", END)

workflow = builder.compile()

# 分别运行一次已知编号和不存在的编号，观察各自经过哪个节点。
for task_id in (7, 99):
    final_state = workflow.invoke({"task_id": task_id})
    print("最终状态：", final_state)

# 运行结果：任务 7 进入 format_result，任务 99 进入 task_not_found。
