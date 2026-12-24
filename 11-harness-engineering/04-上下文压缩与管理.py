"""在固定字符预算下保留目标、最新状态和最近的完整交互。"""

# 在仓库根目录运行：.venv/bin/python '11-harness-engineering/04-上下文压缩与管理.py'

# json 解析最后一条消息，检查压缩后是否仍能恢复任务状态。
import json

# build_context 优先放入必需消息，再从最近一轮向前分配空间。
from harness import build_context

task = {"task_id": 7, "title": "学习 LangGraph", "done": False}
feedback = "上次写入未生效，请根据最新查询结果决定下一步"
# 每一项包含模型提出的操作和程序给出的反馈，必须成对取舍。
history = [
    ("查询任务 7", "任务未完成"),
    ("尝试修改任务 8", "拒绝，只允许操作任务 7"),
    ("更新任务 7", "响应超时，回读后任务仍未完成"),
]
for limit in (600, 250, 20):
    print("\n字符预算：", limit)
    try:
        messages = build_context(7, task, feedback, history=history, char_limit=limit)
    except ValueError as error:
        # 连目标和最新状态都放不下时停止，避免截断 JSON 或丢掉授权规则。
        print("停止发送：", error)
        continue

    size = sum(len(message["content"]) for message in messages)
    print("实际字符数：", size, "保留轮次：", (len(messages) - 3) // 2)
    for message in messages:
        print(message["role"], message["content"])
    state = json.loads(messages[-1]["content"])
    assert size <= limit and state["task"] == task and state["feedback"] == feedback

# 练习：把 can_write 改成 False，观察撤销授权后哪些旧消息被丢弃。
# 字符数用于演示消息取舍。第 7 节单独处理模型报告的 Token 用量。
