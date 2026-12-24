"""把两次任务的事件写成 JSON Lines，再按运行编号还原各自的执行过程。"""

# 在仓库根目录运行：.venv/bin/python '11-harness-engineering/08-执行链路追踪与可观测性.py'

# json 负责每条事件的序列化和反序列化。
import json
# defaultdict 为新编号自动创建事件列表。
from collections import defaultdict
# Path 定位日志文件。
from pathlib import Path
# TemporaryDirectory 在演示结束后清理日志。
from tempfile import TemporaryDirectory

# offline 使用本地策略。
from decisions import offline
# evaluate 可以模拟工具误报成功。
from evaluation import evaluate

runs = defaultdict(list)
with TemporaryDirectory() as directory:
    path = Path(directory) / "trace.jsonl"
    with path.open("w", encoding="utf-8") as log:
        for scenario in ("正常写入", "首次误报"):
            result = evaluate(offline, scenario=scenario)
            for event in result["trace"]:
                # 日志只记录事件字段，不保存密钥、原始提示词或任务正文。
                print(json.dumps(event, ensure_ascii=False), file=log)

    with path.open(encoding="utf-8") as log:
        for line in log:
            event = json.loads(line)
            runs[event["run_id"]].append(event)

for run_id, events in runs.items():
    print("\n运行编号：", run_id)
    writes = 0
    model_ms = 0
    db_ms = 0
    for event in events:
        # ms 是累计耗时，duration_ms 是单次操作耗时。累计值不能相加。
        name = event["event"]
        if name == "决策":
            model_ms += event["duration_ms"]
        if name in ("读取数据库", "写入"):
            db_ms += event["duration_ms"]
        if name == "写入":
            writes += 1
        print(f'第 {event["round"]} 轮 | {event["ms"]} ms | {name}', event.get("feedback", ""))

    print("决策耗时（毫秒）：", model_ms, "数据库操作耗时（毫秒）：", db_ms)
    print("补写次数：", max(0, writes - 1), "停止原因：", events[-1]["reason"])

# 练习：找到第一次报告写入成功、下一次核验却仍未完成的那一轮。
