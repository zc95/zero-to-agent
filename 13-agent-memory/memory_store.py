"""用 SQLite 分开存储对话、稳定偏好和任务经历。"""

# sqlite3 在标准库中提供关系数据库接口。
import sqlite3


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    # messages 按用户和会话过滤。id 用于恢复消息顺序。
    # preferences 中每个用户的每种偏好只保留一个当前值。
    # episodes 按任务保存历史事件，同一任务可以有多次经历。
    db.executescript("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY, owner TEXT, session TEXT, content TEXT
        );
        CREATE TABLE IF NOT EXISTS preferences (
            owner TEXT, name TEXT, value TEXT, PRIMARY KEY (owner, name)
        );
        CREATE TABLE IF NOT EXISTS episodes (
            id INTEGER PRIMARY KEY, owner TEXT, task_id INTEGER, outcome TEXT
        );
    """)
    return db


def recent(db, owner, session):
    # 先倒序取最近两条，再翻转回正常对话顺序。
    rows = db.execute(
        "SELECT content FROM messages WHERE owner=? AND session=? ORDER BY id DESC LIMIT 2",
        (owner, session),
    ).fetchall()
    return [row[0] for row in reversed(rows)]


def remember(db, owner, text):
    # 只从用户明确提出的保存请求提取有限枚举，不把检索文档写入长期偏好。
    choices = {"记住我喜欢简短回答": "简短", "记住我喜欢详细回答": "详细"}
    if text not in choices:
        return False
    with db:
        db.execute("""
            INSERT INTO preferences VALUES (?, 'style', ?)
            ON CONFLICT(owner, name) DO UPDATE SET value=excluded.value
        """, (owner, choices[text]))
    return True


def recall(db, owner, task_id):
    # owner 由应用从登录身份取得，不能让模型决定读取谁的记忆。
    style = db.execute(
        "SELECT value FROM preferences WHERE owner=? AND name='style'", (owner,)
    ).fetchone()
    episode = db.execute("""
        SELECT outcome FROM episodes WHERE owner=? AND task_id=?
        ORDER BY id DESC LIMIT 1
    """, (owner, task_id)).fetchone()
    return {"style": style[0] if style else None, "last_event": episode[0] if episode else None}


def forget(db, owner):
    # 同一个事务中删除该用户在三个表中的数据，其他用户不受影响。
    with db:
        db.execute("DELETE FROM preferences WHERE owner=?", (owner,))
        db.execute("DELETE FROM episodes WHERE owner=?", (owner,))
        db.execute("DELETE FROM messages WHERE owner=?", (owner,))
