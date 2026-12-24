"""先观察最短的决策、执行、反馈循环。这里只允许操作内存里的任务 7。"""

# 在仓库根目录运行：.venv/bin/python '11-harness-engineering/02-构建基础Agent运行循环.py'

# closing 在练习结束时关闭连接。
from contextlib import closing

# offline 根据当前消息提出下一步操作。
from decisions import offline
# build_context 根据任务状态组织消息。
# complete_task 更新任务。
# open_tasks 创建练习数据库。
# query_task 查询当前状态。
from harness import build_context, complete_task, open_tasks, query_task

with closing(open_tasks()) as db:
    task = None
    for step in range(1, 4):
        messages = build_context(7, task, "观察基础循环")
        # 固定策略不产生 Token，用下划线忽略第二个返回值。
        call, _ = offline(messages, timeout=10, max_tokens=512)
        print("第", step, "轮提议：", call)
        if call["tool"] == "query_task":
            task = query_task(db, 7)
            print("查询结果：", task)
        elif call["tool"] == "complete_task":
            print("工具报告更新行数：", complete_task(db, 7))
            break

# 思考：如果工具返回 1，但任务实际未完成，这个循环能发现吗？
