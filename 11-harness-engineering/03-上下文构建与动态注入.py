"""同一个用户目标，在查询前、查询后和撤销权限后需要不同的规则。"""

# 在仓库根目录运行：.venv/bin/python '11-harness-engineering/03-上下文构建与动态注入.py'

# build_context 只选择当前阶段需要的规则。
from harness import build_context

task = {"task_id": 7, "title": "学习 LangGraph", "done": False}
# 第一个字段记录是否查到任务，第二个字段代表当前授权。
for result, can_write in [(None, True), (task, True), (task, False)]:
    messages = build_context(7, result, "根据当前权限决定下一步", can_write)
    print("\n当前写权限：", can_write)
    for message in messages:
        print(message["role"], message["content"])

# 练习：观察最后一次输出。即使提示词里禁止写入，程序仍要执行第 5 节的权限检查。
