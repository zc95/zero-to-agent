"""观察 Agent 循环正常结束和达到次数上限。"""

# 在仓库根目录运行：.venv/bin/python '07-agent-langchain/03-循环停止条件.py'
# 本例使用预先准备的模拟结果，不调用模型 API，也不连接数据库。
# 依次观察模型返回最终回答，以及模型一直请求工具时程序如何停止。

# 每种场景最多模拟请求模型 3 次，避免循环一直运行。
max_rounds = 3


# 用 Python 字典模拟模型返回的结果，不代表真实模型一定会这样回答。
# scenario 为 normal 时，第二次返回最终回答；为 repeat 时，每次都请求工具。
def mock_model(scenario: str, round_number: int) -> dict:
    if scenario == "normal" and round_number == 2:
        return {"type": "answer", "content": "任务 7 尚未完成。"}
    return {"type": "tool_call", "name": "get_task_status", "task_id": 7}


# 用同一段循环分别观察两种结果。
for scenario in ["normal", "repeat"]:
    print(f"\n当前场景：{scenario}")

    # range(1, max_rounds + 1) 产生 1、2、3，代表模拟请求的轮数。
    for round_number in range(1, max_rounds + 1):
        print(f"第 {round_number} 次请求模型")
        result = mock_model(scenario, round_number)

        # 模拟模型返回最终回答时，break 立即结束当前场景的内层循环。
        if result["type"] == "answer":
            print("模型回答：", result["content"])
            break

        # 这里仅打印模拟的工具结果，重点观察循环如何停止。
        print("模型请求工具：", result["name"], "任务编号：", result["task_id"])
        print("模拟工具结果：任务未完成")
    else:
        # 内层 for 跑完全部轮数、没有遇到 break 时，执行 else。
        # 场景 repeat 一直请求工具，因此会在这里停止。
        print("已达到请求次数上限，停止执行。")

# 练习结论：模型给出最终回答时结束循环；一直请求工具时达到上限后停止。
