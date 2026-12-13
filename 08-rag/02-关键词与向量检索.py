"""用同一组段落对比关键词匹配和向量检索。"""

# 首次运行前安装依赖：.venv/bin/python -m pip install fastembed
# 在仓库根目录运行：.venv/bin/python '08-rag/02-关键词与向量检索.py'
# 首次运行会下载嵌入模型，文本的向量计算在本机完成。

# dist：计算两个向量之间的欧氏距离，距离越小排得越靠前。
from math import dist

# TextEmbedding：加载嵌入模型，将文字转换成一组数字。
from fastembed import TextEmbedding


question = "如何为每个项目创建独立的 Python 环境？"
# 这里手动指定要查找的文字，改 question 后 keyword 也会保持原值。
keyword = "隔离依赖"
passages = [
    "使用 pip 安装第三方包，并通过 requirements.txt 记录依赖。",
    "在项目目录创建 Python 虚拟环境，为每个项目单独安装需要的包。",
    "执行 SQL 查询后，可以用 ORDER BY 对结果排序。",
]

print("问题：", question)
print("\n关键词匹配：")
# 用空列表保存找到的段落。
matches = []
for passage in passages:
    # in 检查当前段落是否包含完整的关键词。
    if keyword in passage:
        # append() 把符合条件的段落加到列表末尾。
        matches.append(passage)
if matches:
    for passage in matches:
        print(passage)
else:
    print(f"没有段落包含「{keyword}」。")

# 用同一个中文嵌入模型处理问题和候选段落，得到可比较的向量。
embedding = TextEmbedding("BAAI/bge-small-zh-v1.5")
# list() 把逐个生成的段落向量收集起来，顺序与 passages 一致。
passage_vectors = list(embedding.passage_embed(passages))
# query_embed() 可接收一个问题。next() 取出这次生成的唯一一个问题向量。
query_vector = next(embedding.query_embed(question))

# zip() 把每段原文和它的向量一一配对。
ranking = []
for passage, vector in zip(passages, passage_vectors):
    # 每项先放距离，再放原文，便于按距离排序后展示原文。
    ranking.append((dist(query_vector, vector), passage))

print(f"\n向量检索（每段 {len(query_vector)} 维，按距离从小到大）：")
# 元组会优先比较第一个元素。因此 sorted() 先按距离排序。
# 循环时把每个 (距离, 原文) 元组拆开，分别赋给 distance 和 passage。
for distance, passage in sorted(ranking):
    # :.3f 把距离显示到小数点后 3 位，排序时仍使用原始距离。
    print(f"距离 {distance:.3f}，{passage}")

# 练习结论：固定关键词「隔离依赖」在两次运行中都没有命中。
# 第一次提问时，虚拟环境段落排第二（距离 1.013）。
# 改问如何创建独立的 Python 环境后，该段排第一（距离 0.711）。
