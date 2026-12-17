"""按顺序查询候选任务，找到任务或查完候选编号后结束。"""

# 在仓库根目录运行：.venv/bin/python '09-langgraph/03-循环.py'

# TypedDict 声明字典字段，NotRequired 标记可省略的字段，Literal 限定可返回的节点名。
from typing import Literal, NotRequired, TypedDict

# StateGraph 用来搭建工作流。START 和 END 分别标记入口和出口。
from langgraph.graph import END, START, StateGraph


class TaskState(TypedDict):
    # 启动时传入候选编号。每查一次，就从待查列表里去掉一个编号。
    remaining_task_ids: list[int]
    # 记录刚刚查询的任务编号。
    task_id: NotRequired[int]
    # 查到时写入标题，查不到时写入 None。
    title: NotRequired[str | None]
    # 找到任务或查完候选编号后写入结果。
    result: NotRequired[str]


tasks = {7: "学习 LangGraph"}


def query_task(current_data: TaskState) -> TaskState:
    """查询一个候选编号，同时更新待查列表。"""
    remaining_task_ids = current_data["remaining_task_ids"]
    if not remaining_task_ids:
        return {"remaining_task_ids": [], "title": None}

    # 取列表中的第一个编号，只查这一条。
    task_id = remaining_task_ids[0]
    title = tasks.get(task_id)
    print(f"查询任务：{task_id}")
    # [1:] 取出第一个编号之后的所有编号，留给下一轮。
    return {
        "remaining_task_ids": remaining_task_ids[1:],
        "task_id": task_id,
        "title": title,
    }


def route_after_query(
    current_data: TaskState,
) -> Literal["format_result", "query_task", "task_not_found"]:
    """查到就整理，还有候选就再查一次，查完就提示。"""
    if current_data["title"] is not None:
        return "format_result"
    if current_data["remaining_task_ids"]:
        return "query_task"
    return "task_not_found"


def format_result(current_data: TaskState) -> dict[str, str]:
    """把找到的任务标题整理成一句话。"""
    task_id = current_data["task_id"]
    title = current_data["title"]
    print(f"整理标题：{title}")
    return {"result": f"任务 {task_id}：{title}"}


def task_not_found(current_data: TaskState) -> dict[str, str]:
    """候选编号用完后写入提示。"""
    return {"result": "没有找到任何候选任务"}


builder = StateGraph(TaskState)
builder.add_node("query_task", query_task)
builder.add_node("format_result", format_result)
builder.add_node("task_not_found", task_not_found)

builder.add_edge(START, "query_task")
# 查不到且还有候选编号时，路由函数返回 query_task，让流程回到查询节点。
builder.add_conditional_edges("query_task", route_after_query)
builder.add_edge("format_result", END)
builder.add_edge("task_not_found", END)

workflow = builder.compile()

for task_ids in ([99, 7], [98, 99]):
    print(f"候选编号：{task_ids}")
    final_state = workflow.invoke({"remaining_task_ids": task_ids})
    print("最终状态：", final_state)

# 运行结果：[99, 7] 查两次后找到任务，[98, 99] 查完两个编号后返回未找到提示。
