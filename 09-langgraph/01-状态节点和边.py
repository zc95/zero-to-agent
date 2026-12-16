"""用两个节点查询模拟任务并整理查询结果。"""

# 在仓库根目录运行：.venv/bin/python '09-langgraph/01-状态节点和边.py'

# TypedDict 声明字典的字段类型。NotRequired 表示运行开始时可以省略该字段。
from typing import NotRequired, TypedDict

# StateGraph 用来搭建工作流。START 和 END 分别标记入口和出口。
from langgraph.graph import END, START, StateGraph


class TaskState(TypedDict):
    # 开始运行时，只需要传入任务编号。
    task_id: int
    # 查询节点写入任务标题，整理节点再写入最终文字。
    title: NotRequired[str]
    result: NotRequired[str]


# 用字典模拟任务库，键是任务编号，值是任务标题。
tasks = {7: "学习 LangGraph"}


def query_task(current_data: TaskState) -> dict[str, str]:
    """从当前状态读取任务编号，查询对应标题。"""
    # 从工作流传给节点的当前数据里取出任务编号。
    task_id = current_data["task_id"]
    # 用任务编号从模拟任务库里查出标题。
    title = tasks[task_id]
    print(f"查询任务：{task_id}")
    # LangGraph 把返回值合并进状态，保留已有的 task_id。
    return {"title": title}


def format_result(current_data: TaskState) -> dict[str, str]:
    """读取上一步写入的标题，整理成一句话。"""
    print(f"整理标题：{current_data['title']}")
    return {"result": f"任务 {current_data['task_id']}：{current_data['title']}"}


# 先注册两个节点，再用边规定执行顺序。
builder = StateGraph(TaskState)
builder.add_node("query_task", query_task)
builder.add_node("format_result", format_result)
builder.add_edge(START, "query_task")
builder.add_edge("query_task", "format_result")
builder.add_edge("format_result", END)

# compile() 生成可运行的工作流。invoke() 传入初始状态，返回结束时的状态。
workflow = builder.compile()
final_state = workflow.invoke({"task_id": 7})
print("最终状态：", final_state)
