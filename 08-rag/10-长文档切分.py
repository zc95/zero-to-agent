"""对比固定长度切分，以及给相邻文档块保留重叠。"""

# 在仓库根目录运行：.venv/bin/python '08-rag/10-长文档切分.py'

# 用一段较短的模拟正文，方便在终端里看到每一处切口。
document = "项目使用 Python 3.13。请先创建虚拟环境，再安装依赖。安装完成后即可运行练习。"
# 每块最多放 14 个字符，标点和空格也算在内。
chunk_size = 14

print("不重叠的切分结果：")
# range() 生成每块的起点 0、14、28……，到正文末尾就停止。
for start in range(0, len(document), chunk_size):
    # 取从 start 开始的 14 个字符。剩余内容不足 14 个时，就取到正文末尾。
    chunk = document[start : start + chunk_size]
    print(f"从位置 {start} 开始，共 {len(chunk)} 个字符：{chunk}")


# 每块仍最多 14 个字符。每次向后移动 8 个位置，相邻两块就重叠 6 个字符。
overlap = 6
step = chunk_size - overlap

print("\n保留重叠的切分结果：")
for start in range(0, len(document), step):
    chunk = document[start : start + chunk_size]
    print(f"从位置 {start} 开始，共 {len(chunk)} 个字符：{chunk}")
    # 当前块已经读到正文末尾，结束切分，避免重复取尾部。
    if start + chunk_size >= len(document):
        break

# 结果：不重叠时，3.13 跨了两块。有重叠时，第二块保留了完整版本号。
