"""两名用户即使使用相同的会话编号，也只能看到自己的消息。"""

# 在仓库根目录运行：.venv/bin/python '13-agent-memory/01-会话窗口与用户隔离.py'

# closing 在退出时关闭连接。
from contextlib import closing

# connect 创建练习表。
# recent 取指定用户当前会话的最近两条消息。
from memory_store import connect, recent

with closing(connect()) as db:
    with db:
        db.executemany("INSERT INTO messages(owner, session, content) VALUES (?, ?, ?)", [
            ("A", "s1", "你好"), ("A", "s1", "查任务 7"), ("B", "s1", "查任务 8"),
            ("A", "s1", "只看状态"), ("A", "s2", "开始新会话"),
        ])
    for owner, session in [("A", "s1"), ("B", "s1"), ("A", "s2")]:
        print(owner, session, recent(db, owner, session))
    assert recent(db, "A", "s1") == ["查任务 7", "只看状态"]
    assert recent(db, "B", "s1") == ["查任务 8"]
    assert recent(db, "A", "s2") == ["开始新会话"]
