"""把动态提示、权限检查、执行预算、核验和追踪放在同一条链路上。"""

# 在仓库根目录运行：.venv/bin/python '11-harness-engineering/12-综合实践.py'
# 追加 --live 调用 DeepSeek，最多 4 轮，按实际用量计费。

# ArgumentParser 读取命令行选项。
from argparse import ArgumentParser
# closing 负责关闭数据库连接。
from contextlib import closing

# build_decider 切换决策来源，保持执行规则不变。
from decisions import build_decider
# open_tasks 创建只含任务 7 的练习数据库。
# query_task 用于独立验证结果。
# run_agent 执行完整循环。
from harness import open_tasks, query_task, run_agent

parser = ArgumentParser()
parser.add_argument("--live", action="store_true", help="使用 DeepSeek")
parser.add_argument("--read-only", action="store_true", help="撤销写权限")
args = parser.parse_args()

with closing(open_tasks()) as db:
    result = run_agent(
        db,
        build_decider(args.live),
        task_id=7,
        # 权限由调用者传入。
        can_write=not args.read_only,
        # 每轮最多一个提议，被拒绝也会占一轮。
        max_rounds=4,
        # 只统计模型实际触发的工具执行。
        max_calls=3,
        # 按响应报告的输入和输出总量结算。
        token_limit=4096,
        # 两次检查之间的阻塞操作可能超过此时间。
        seconds=60,
    )
    for event in result["trace"]:
        print(event)
    task = query_task(db, 7)
    print("最终任务：", task)
    print("停止原因：", result["reason"])
    print("累计 Token：", result["tokens"] if args.live else "未调用模型")
    if args.read_only:
        assert not task["done"]
    if not result["success"] or not task["done"]:
        raise SystemExit(1)
