"""观察相同的写入请求在不同授权下能否执行。"""

# 在仓库根目录运行：.venv/bin/python '11-harness-engineering/05-工具权限与执行约束.py'

# check_call 在真正调用工具之前检查请求。
from harness import check_call

# 每组依次是工具名、模型提出的编号、程序授予的写权限。
cases = [
    ("query_task", 7, False),
    ("complete_task", 7, False),
    ("complete_task", 7, True),
    ("complete_task", 8, True),
    ("delete_task", 7, True),
    ("query_task", "7", False),
]

for tool, number, can_write in cases:
    call = {"tool": tool, "task_id": number}
    # 允许操作的任务固定为 7，不能从模型返回值里取。
    error = check_call(call, task_id=7, can_write=can_write)
    print(call, "写权限：", can_write, "检查结果：", error or "允许执行")
