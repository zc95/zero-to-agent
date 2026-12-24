"""固定响应消耗，分别触发轮次、工具、Token 和时间限制。"""

# 在仓库根目录运行：.venv/bin/python '11-harness-engineering/07-Token预算与超时控制.py'

# closing 关闭数据库。
from contextlib import closing
# sleep 模拟慢响应。
from time import sleep

# open_tasks 隔离不同实验的数据。
# run_agent 在每轮检查剩余额度。
from harness import open_tasks, run_agent


def repeat_query(messages, timeout, max_tokens):
    # 模拟输入和输出合计 100 Token。max_tokens 只限制输出。
    if timeout < 0.05:
        sleep(0.02)
    return {"tool": "query_task", "task_id": 7}, 100


# 每组只让其中一项先耗尽。**options 将字典展开成关键字参数。
cases = [
    ({"max_rounds": 1}, "模型轮次已用完"),
    ({"max_calls": 1}, "工具次数已用完"),
    ({"token_limit": 100}, "Token 预算已用完"),
    ({"token_limit": 80}, "超出 Token 预算"),
    ({"seconds": 0.01}, "执行超时"),
]
for options, expected in cases:
    with closing(open_tasks()) as db:
        # 允许写入以排除只读提前停止的影响，策略仍只提出查询。
        result = run_agent(db, repeat_query, can_write=True, **options)
    print(options, result["reason"], "模拟 Token：", result["tokens"], "工具次数：", result["calls"])
    assert result["reason"] == expected
    if expected in ("超出 Token 预算", "执行超时"):
        assert result["calls"] == 0
