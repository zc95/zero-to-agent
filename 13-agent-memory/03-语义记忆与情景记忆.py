"""稳定偏好影响表达方式，过去的任务经历只作为背景。"""

# 在仓库根目录运行：.venv/bin/python '13-agent-memory/03-语义记忆与情景记忆.py'

# closing 关闭数据库连接。
from contextlib import closing

# connect 创建内存数据库。
# recall 按用户和任务取回相关内容。
# remember 保存明确的长期偏好。
from memory_store import connect, recall, remember

with closing(connect()) as db:
    remember(db, "A", "记住我喜欢详细回答")
    with db:
        db.executemany("INSERT INTO episodes(owner, task_id, outcome) VALUES (?, ?, ?)", [
            ("A", 7, "第一次查询超时"), ("A", 7, "上次查询时未完成"),
            ("A", 8, "已归档"), ("B", 7, "其他用户的记录"),
        ])

    memory = recall(db, "A", 7)
    print("召回结果", memory)
    # 模拟本次工具返回的新状态。旧的任务经历不能覆盖当前事实。
    current = {"task_id": 7, "done": True}
    answer = "已完成" if current["done"] else "未完成"
    if memory["style"] == "详细":
        answer = f"任务 7 当前{answer}。历史记录显示，{memory['last_event']}。"
    print(answer)
    assert memory["last_event"] == "上次查询时未完成"
    assert recall(db, "A", 99)["last_event"] is None
