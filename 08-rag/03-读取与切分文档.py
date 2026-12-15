"""读取项目 README，按 Markdown 标题切分并保留来源。"""

# 在仓库根目录运行：.venv/bin/python '08-rag/03-读取与切分文档.py'
# 本例使用根目录 README 的标题格式，只读取本地文件。

# Path：定位 README 文件并读取文件内容。
from pathlib import Path

# __file__ 是当前脚本的路径。向上两层回到仓库根目录。
repository_root = Path(__file__).resolve().parent.parent
# Path 对象用 / 拼接路径，这里把仓库目录和 README 文件名拼在一起。
document_path = repository_root / "README.md"
# read_text() 用 UTF-8 读取整个文件，得到一个字符串。
# splitlines() 把它拆成字符串列表。lines 的每一项对应原文的一行，不含行尾换行符。
lines = document_path.read_text(encoding="utf-8").splitlines()

# sections 是切分结果，里面会放入每个小节的文件名、标题和正文。
sections = []
# 还没读到第一个标题，所以暂时没有小节接收正文。
current_section = None

for line in lines:
    # 这个 README 使用 #、## 和 ### 开头的标题。遇到标题时创建一个新小节。
    if line.startswith(("# ", "## ", "### ")):
        # 按第一个空格切开，左边是井号，右边是完整标题。
        title = line.split(" ", 1)[1]
        # 先保存文件名和标题，正文逐行加入 lines 列表。
        current_section = {
            "source": document_path.name,
            "title": title,
            "lines": [],
        }
        # 把当前小节字典放进总列表，后面往它的 lines 加正文时，列表里的同一个字典也会更新。
        sections.append(current_section)
    elif current_section is not None:
        # 正文归入最近的标题，直到遇到下一个标题。
        current_section["lines"].append(line)

print(f"共找到 {len(sections)} 个标题。")
for section in sections:
    # join() 把正文行列表用换行符连成一个字符串，strip() 去掉首尾空白。
    content = "\n".join(section["lines"]).strip()
    # 某些标题只用来组织子标题，没有自己的正文，跳过这类小节。
    # continue 跳过这个小节，直接开始处理下一个。
    if not content:
        continue

    print(f"\n来源：{section['source']} / {section['title']}")
    # 预览只展示开头 120 个字符，完整正文仍保存在小节中。
    print("正文预览：", content[:120])

# 练习结论：按标题切分 README 后，每个小节都保留了文件名、标题和对应的正文。
