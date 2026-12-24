"""更新同一偏好，再验证删除范围和重复删除。"""

# 在仓库根目录运行：.venv/bin/python '13-agent-memory/04-记忆更新与遗忘.py'

# closing 关闭数据库连接。
from contextlib import closing

# connect 创建测试数据库。
# forget 删除指定用户的记录。
# recall 读取长期记忆。
# recent 读取短期记忆。
# remember 更新偏好。
from memory_store import connect, forget, recall, recent, remember

with closing(connect()) as db:
    for owner in ("A", "B"):
        remember(db, owner, "记住我喜欢简短回答")
        with db:
            db.execute("INSERT INTO messages(owner, session, content) VALUES (?, 's1', '查询')", (owner,))
            db.execute("INSERT INTO episodes(owner, task_id, outcome) VALUES (?, 7, '完成')", (owner,))

    remember(db, "A", "记住我喜欢详细回答")
    assert recall(db, "A", 7)["style"] == "详细"
    print("更新后", recall(db, "A", 7))
    for _ in range(2):
        forget(db, "A")
        assert recent(db, "A", "s1") == []
        assert recall(db, "A", 7) == {"style": None, "last_event": None}
        assert recent(db, "B", "s1") == ["查询"]
        assert recall(db, "B", 7) == {"style": "简短", "last_event": "完成"}
    print("删除后", recall(db, "A", 7), "其他用户", recall(db, "B", 7))
