"""在执行删除工具前征求用户确认。"""

# 在仓库根目录运行：.venv/bin/python '06-tool-calling/08-工具执行前确认.py'
# 本例使用本地模拟数据和工具调用，不连接数据库，也不调用模型 API。
# 流程：模拟模型提出删除请求 → 展示操作 → 用户确认 → 程序决定是否执行。

# 模拟任务数据，键是任务编号，值是任务标题。
# 每次重新运行脚本，都会重新创建这份数据。
tasks = {7: "学习 Python"}

# 模拟模型提出的工具名称和参数；实际场景中，它们来自模型的工具调用结果。
tool_call = {"name": "delete_task", "task_id": 7}


# 定义删除工具。模型提出调用后，仍由 Python 程序决定是否执行这个函数。
def delete_task(task_id: int) -> None:
    # pop() 按键删除字典中的数据，类似 JavaScript 的 delete tasks[task_id]。
    tasks.pop(task_id)


# 先检查工具名称和任务是否存在，避免确认一个无法执行的请求。
if tool_call["name"] != "delete_task":
    print("未知工具，无法执行。")
elif tool_call["task_id"] not in tasks:
    print("任务不存在，无法删除。")
else:
    # 获取准备删除的任务编号和标题，让用户知道自己正在确认什么。
    task_id = tool_call["task_id"]
    title = tasks[task_id]
    print(f"模型请求：删除编号为 {task_id} 的任务「{title}」。")

    # input() 等待用户输入，并返回字符串；strip() 去掉输入两端的空白。
    answer = input("确认删除吗？输入 y 确认，输入其他内容取消：").strip()

    # 只有用户明确输入小写 y，程序才执行删除工具。
    if answer == "y":
        delete_task(task_id)
        print("用户已确认，任务已删除。")
    else:
        print("用户未确认，已取消删除。")

# 输出当前任务，便于对比确认和取消后的结果。
print("当前任务：", tasks)

# 练习结论：用户输入 y 才执行删除；未确认时，任务保持不变。
