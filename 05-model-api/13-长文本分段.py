"""按字符数切分本地文档，观察每段内容。"""

# 在仓库根目录运行：.venv/bin/python '05-model-api/13-长文本分段.py'
# 本例只读取本地文件，不会调用模型 API。

# Path 是 Python 标准库中处理文件路径的工具。
from pathlib import Path

# 沿用第十一节的 FastAPI 文档。
document_path = Path(__file__).resolve().parent.parent / "04-fastapi" / "README.md"
document = document_path.read_text(encoding="utf-8")

# 每段最多取 250 个字符。字符数与模型使用的 Token 数不是同一个单位。
chunk_size = 250

print("=== 按字符数切分 ===")

# range(开始位置, 结束位置, 步长) 每次向后移动 250 个字符。
# 例如长度是 600 时，起始位置依次是 0、250、500。
for start in range(0, len(document), chunk_size):
    # 字符串切片取出从 start 开始、最多 250 个字符的一段。
    # 末尾不足 250 个字符时，切片会取到文本结尾。
    chunk = document[start : start + chunk_size]
    print(f"\n起始位置：{start}，本段字符数：{len(chunk)}")
    print(chunk)

# 固定字符数可能把句子或链接从中间切开。
