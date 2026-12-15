"""用同一组段落对比关键词匹配和向量检索。"""

# 首次运行前安装依赖：.venv/bin/python -m pip install fastembed
# 在仓库根目录运行：.venv/bin/python '08-rag/02-关键词与向量检索.py'
# 首次运行会下载嵌入模型，文本的向量计算在本机完成。

# dist：计算两个向量之间的欧氏距离，距离越小排得越靠前。
from math import dist

# TextEmbedding：加载嵌入模型，将文字转换成一组数字。
from fastembed import TextEmbedding


question = "如何为每个项目创建独立的 Python 环境？"
# 关键词检索只查下面这串字。向量检索用上面的 question。两者可以分别修改。
# 试把 keyword 改为「虚拟环境」，第二段就会被关键词检索找到。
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
    # in 检查这些字是否在当前段落连续出现，类似 JS 的 passage.includes(keyword)。
    if keyword in passage:
        # append() 把符合条件的段落加到列表末尾。
        matches.append(passage)
# 有匹配时打印原文。matches 为 [] 时走下面的 else。
if matches:
    for passage in matches:
        print(passage)
else:
    print(f"没有段落包含「{keyword}」。")

# 先按名称加载中文模型。embedding 是后面用来把文字转成向量的对象。
embedding = TextEmbedding("BAAI/bge-small-zh-v1.5")
# passage_embed() 给每段原文生成一个向量。list() 收集全部 3 个，顺序与原文相同。
passage_vectors = list(embedding.passage_embed(passages))
# query_embed() 处理用户的问题。这里只有一个问题，用 next() 取出唯一一条结果。
# query_vector 是整条问题向量，有 512 个数字，接下来用它和每个段落向量比距离。
query_vector = next(embedding.query_embed(question))

# ranking 先从空列表开始。循环按原文顺序收集结果，每项是（距离，原文）。
ranking = []
# zip() 把两份列表按位置配对。每次循环拿到一段原文和它自己的向量。
for passage, vector in zip(passages, passage_vectors):
    # dist() 比较同一个问题向量和当前段落的向量，得到一个距离。
    # append() 把（距离，原文）作为一项加到列表末尾，排序后还能找到对应的原文。
    ranking.append((dist(query_vector, vector), passage))

print(f"\n向量检索（每段 {len(query_vector)} 维，按距离从小到大）：")
# sorted() 生成一个新列表。每项的第一个值是距离，所以距离小的排在前面。
# 每次取出一对（距离，原文），分别赋给 distance 和 passage，再打印出来。
for distance, passage in sorted(ranking):
    # :.3f 把距离显示到小数点后 3 位，排序时仍使用原始距离。
    print(f"距离 {distance:.3f}，{passage}")

# 练习结论：固定关键词「隔离依赖」在两次运行中都没有命中。
# 第一次提问时，虚拟环境段落排第二（距离 1.013）。
# 改问如何创建独立的 Python 环境后，该段排第一（距离 0.711）。
