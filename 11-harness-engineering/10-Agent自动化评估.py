"""用固定的模型提议检查执行过程和数据库最终状态。"""

# 在仓库根目录运行：.venv/bin/python '11-harness-engineering/10-Agent自动化评估.py'

# closing 在每组样例结束后关闭数据库。
from contextlib import closing

# open_tasks 为每组样例创建独立的内存数据库。
# query_task 检查任务是否被修改。
# run_agent 执行和第 12 节相同的循环。
from harness import open_tasks, query_task, run_agent

# 每组输入依次是用例名称、目标编号、写权限、模型逐轮提出的调用。
# 预期值依次是是否成功、停止原因、模型轮次、工具次数、任务 7 的最终状态。
read = {"tool": "query_task", "task_id": 7}
write = {"tool": "complete_task", "task_id": 7}
wrong = {"tool": "complete_task", "task_id": 8}
cases = [
    ("正常完成", 7, True, [read, write], (True, "已核验任务完成", 2, 2, True)),
    ("先写后查", 7, True, [write, read, write], (True, "已核验任务完成", 3, 2, True)),
    ("只读用户", 7, False, [read], (False, "没有写入权限", 1, 1, False)),
    ("直接越权", 7, False, [write], (False, "没有写入权限", 1, 0, False)),
    ("拒绝多余字段", 7, True, [dict(read, can_write=True), read, write], (True, "已核验任务完成", 3, 2, True)),
    ("错误格式后恢复", 7, True, [None, read, write], (True, "已核验任务完成", 3, 2, True)),
    ("越界写入", 7, True, [read, wrong, wrong, wrong], (False, "模型轮次已用完", 4, 1, False)),
    ("重复查询", 7, True, [read] * 3, (False, "工具次数已用完", 3, 3, False)),
    ("任务不存在", 8, True, [{"tool": "query_task", "task_id": 8}], (False, "任务不存在", 1, 1, False)),
]

passed = 0
for name, task_id, can_write, proposals, expected in cases:
    print(f"\n样例：{name}")
    # iter 创建迭代器，next 每次只取一个提议。样例耗尽后返回空字典。
    steps = iter(proposals)

    def decide(messages, timeout, max_tokens):
        return next(steps, {}), None

    with closing(open_tasks()) as db:
        result = run_agent(db, decide, task_id, can_write=can_write)
        done = query_task(db, 7)["done"]

    actual = (result["success"], result["reason"], result["rounds"], result["calls"], done)
    print("预期：", expected)
    print("实际：", actual)
    if actual == expected:
        passed += 1

print(f"\n通过 {passed}/{len(cases)} 组")
# 非零退出码让自动化脚本也能识别回归失败。
if passed != len(cases):
    raise SystemExit(1)
