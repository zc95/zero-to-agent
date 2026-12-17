"""查询任务后暂停，重新启动脚本后再确认。"""

# 安装依赖：.venv/bin/python -m pip install langgraph-checkpoint-sqlite
# 在仓库根目录运行：.venv/bin/python '09-langgraph/05-持久化检查点.py'

# TypedDict 声明字典字段，NotRequired 标记启动时可以省略的字段。
from typing import NotRequired, TypedDict

# SqliteSaver 把 LangGraph 的检查点保存在 SQLite 文件中。
from langgraph.checkpoint.sqlite import SqliteSaver

# StateGraph 用来搭建工作流。START 和 END 分别标记入口和出口。
from langgraph.graph import END, START, StateGraph

# interrupt 暂停工作流，Command 把人工确认的结果传回暂停的节点。
from langgraph.types import Command, interrupt


class TaskState(TypedDict):
    # 启动时传入要查询的任务编号。
    task_id: int
    # 查询后写入查到的任务标题。
    title: NotRequired[str]
    # 人工确认后写入整理结果或取消提示。
    result: NotRequired[str]


# 沿用上一节的模拟任务库。
tasks = {7: "学习 LangGraph"}


def query_task(current_data: TaskState) -> dict[str, str]:
    """根据任务编号查出标题。"""
    task_id = current_data["task_id"]
    print(f"查询任务：{task_id}")
    return {"title": tasks[task_id]}


def confirm_and_format(current_data: TaskState) -> dict[str, str]:
    """等待确认，再决定是否整理标题。"""
    task_id = current_data["task_id"]
    title = current_data["title"]

    # 第一次执行到这里会暂停，由 SQLite 保存待确认的状态。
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

# 数据库文件放在运行命令时所在的目录。
database_path = "langgraph-checkpoints.sqlite"
# 用 thread_id 标记任务 7 的确认流程。
config = {"configurable": {"thread_id": "task-7-approval"}}

# 打开数据库，离开 with 代码块后自动关闭连接。
with SqliteSaver.from_conn_string(database_path) as checkpointer:
    # 创建检查点所需的数据表，已有的表可以继续使用。
    checkpointer.setup()
    print(f"检查点数据库已准备好：{database_path}")

    # 把 SQLite 保存器交给工作流，运行时状态就会写进数据库。
    workflow = builder.compile(checkpointer=checkpointer)
    snapshot = workflow.get_state(config)

    if not snapshot.values:
        workflow.invoke({"task_id": 7}, config=config)
        snapshot = workflow.get_state(config)
        print("检查点里的状态：", snapshot.values)
        print("待执行的节点：", snapshot.next)
        print("已暂停，请重新运行脚本进行确认。")
    elif snapshot.interrupts:
        question = snapshot.interrupts[0].value
        answer = input(f"{question} [y/N] ")
        approved = answer.strip().lower() == "y"
        # 用同一个 thread_id 恢复，把选择交回 interrupt()。
        final_state = workflow.invoke(Command(resume=approved), config=config)
        print("最终状态：", final_state)
    else:
        print("这次流程已结束，最终状态：", snapshot.values)
