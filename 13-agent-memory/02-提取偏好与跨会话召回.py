"""关闭连接再重新打开，比较新会话的消息和用户已保存的偏好。"""

# 在仓库根目录运行：.venv/bin/python '13-agent-memory/02-提取偏好与跨会话召回.py'

# closing 关闭数据库连接。
from contextlib import closing
# Path 拼接文件路径。
from pathlib import Path
# TemporaryDirectory 在示例结束后清理数据库。
from tempfile import TemporaryDirectory

# connect 打开磁盘数据库。
# recall 查询用户记忆。
# recent 读取当前会话窗口。
# remember 按明确的用户请求提取偏好。
from memory_store import connect, recall, recent, remember

with TemporaryDirectory() as directory:
    path = Path(directory) / "memory.sqlite"
    with closing(connect(path)) as db:
        for text in ["这次简短一点", "记住我喜欢简短回答"]:
            saved = remember(db, "A", text)
            print(text, "写入长期偏好", saved)

    with closing(connect(path)) as db:
        print("新会话消息", recent(db, "A", "s2"))
        print("跨会话偏好", recall(db, "A", 7))
        assert recall(db, "A", 7)["style"] == "简短"
        assert recall(db, "B", 7)["style"] is None
