"""按空行切分本地文档，观察每段内容。"""

# 在仓库根目录运行：.venv/bin/python '05-model-api/14-按空行分段.py'
# 本例只读取本地文件，不会调用模型 API。

# Path 是 Python 标准库中处理文件路径的工具。
from pathlib import Path

# 沿用第十三节的 FastAPI 文档。
document_path = Path(__file__).resolve().parent.parent / "04-fastapi" / "README.md"
document = document_path.read_text(encoding="utf-8")

# 按两个连续换行切分，也就是尝试以空行作为段落边界。
# split() 返回一个列表，里面的每个元素是一段文字。
paragraphs = document.split("\n\n")
# 如需一次查看完整列表，可以取消下一行注释。
print(paragraphs)

for paragraph in paragraphs:
    print(f"\n本段字符数：{len(paragraph)}")
    print(paragraph)

# 按空行切分能保留空行之间的内容，但有的段落可能仍然很长。
