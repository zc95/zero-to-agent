"""先列出预期步骤，再根据实际查询结果决定是否继续。"""

# 在仓库根目录运行：.venv/bin/python '14-agent-skills/02-任务规划与提前停止.py'

# answer 根据实际证据生成回答。
# execute 校验计划后按顺序执行。
# plan 提出候选步骤。
from review import answer, execute, plan

# 分别检查只查状态、需要经过、历史为空和目标不存在。
for target, history in [(7, False), (7, True), (8, True), (99, True)]:
    steps = plan(target, history)
    print("\n计划", steps)
    evidence = execute(steps, target, history)
    print("实际执行", list(evidence))
    print("回答", answer(evidence))
    assert ("read_history" in evidence) == (history and target != 99)
