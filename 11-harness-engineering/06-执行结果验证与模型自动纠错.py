"""首次写入误报成功，观察下一轮能否根据核验反馈纠正。"""

# 在仓库根目录运行：.venv/bin/python '11-harness-engineering/06-执行结果验证与模型自动纠错.py'
# 追加 --live 使用 DeepSeek，最多 4 轮，按实际用量计费。

# ArgumentParser 解析是否使用真实模型。
from argparse import ArgumentParser

# build_decider 选择固定策略或真实模型。
from decisions import build_decider
# evaluate 注入故障并核验最终状态。
from evaluation import evaluate

parser = ArgumentParser()
parser.add_argument("--live", action="store_true")
args = parser.parse_args()
result = evaluate(build_decider(args.live), scenario="首次误报")
for event in result["trace"]:
    print(event)
print("写入尝试次数：", result["attempts"])
print("独立核验通过：", result["passed"])
if not result["passed"]:
    raise SystemExit(1)
