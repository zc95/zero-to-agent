"""同一批场景分别运行两次，只有工具报告成功时的回读策略不同。"""

# 在仓库根目录运行：.venv/bin/python '11-harness-engineering/11-Harness优化前后对比.py'
# --live 每组重复实验最多发起 32 次模型请求，按实际用量计费。

# ArgumentParser 解析是否调用真实模型和每组重复次数。
from argparse import ArgumentParser
# mean 计算每次任务的平均开销。
from statistics import mean

# build_decider 让两组共用相同的决策方式。
from decisions import build_decider
# evaluate 每次重新建库，由外部评分器回读数据库。
from evaluation import evaluate

parser = ArgumentParser()
parser.add_argument("--live", action="store_true", help="使用 DeepSeek")
parser.add_argument("--repeat", type=int, default=1, help="每个场景重复运行的次数")
args = parser.parse_args()
if args.repeat < 1:
    parser.error("重复次数必须大于 0")
decide = build_decider(args.live)

# 预期次数用于检查固定策略。提交后超时不能再次写入。
scenarios = {"正常写入": 1, "首次误报": 2, "提交前超时": 2, "提交后超时": 1}
groups = {False: [], True: []}
for index in range(args.repeat):
    for scenario, expected_attempts in scenarios.items():
        print(f"\n第 {index + 1} 次 | {scenario}")
        # 交替运行先后顺序，减小总是先测基线带来的影响。
        for verify in ((False, True) if index % 2 == 0 else (True, False)):
            result = evaluate(decide, verify=verify, scenario=scenario)
            groups[verify].append(result)
            print("回读组" if verify else "基线组", "通过：", result["passed"],
                  "写入次数：", result["attempts"], "停止原因：", result["reason"])
            if result["reason"] in ("模型请求失败", "缺少模型用量"):
                raise SystemExit(result["trace"])
            if not args.live:
                missed = scenario == "首次误报" and not verify
                assert result["passed"] == (not missed)
                assert result["attempts"] == (1 if missed else expected_attempts)

for verify, results in groups.items():
    passed = sum(item["passed"] for item in results)
    false_success = sum(item["false_success"] for item in results)
    print("\n回读组" if verify else "\n基线组", f"通过 {passed}/{len(results)}，误报完成 {false_success} 次")
    print("平均决策轮次：", mean(item["rounds"] for item in results))
    print("平均工具次数：", mean(item["calls"] for item in results))
    print("平均耗时（秒）：", round(mean(item["elapsed"] for item in results), 6))
    if args.live:
        print("平均 Token：", mean(item["tokens"] for item in results))
