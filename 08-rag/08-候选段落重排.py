"""对同一批 README 候选段落重排，对比预期小节的名次变化。"""

# 在仓库根目录运行：.venv/bin/python '08-rag/08-候选段落重排.py'
# 沿用前几节的依赖。首次使用会下载重排模型，计算在本机完成。

# Path：定位仓库根目录的 README。
from pathlib import Path

# TextCrossEncoder：让重排模型同时读取问题和一段原文，给出相关性分数。
from fastembed.rerank.cross_encoder import TextCrossEncoder

# InMemoryVectorStore：在内存里保存文档向量并检索相似段落。
from langchain_core.vectorstores import InMemoryVectorStore

# LocalEmbeddings：生成向量。read_sections：按标题切分 README，保留正文和标题。
from readme_rag import LocalEmbeddings, read_sections


# __file__ 是当前脚本的路径。两次 parent 回到仓库根目录。
document_path = Path(__file__).resolve().parent.parent / "README.md"
# 每个文档对象包含一段正文和它的来源信息。
documents = read_sections(document_path)
# 创建向量库时，把负责生成向量的对象交给它。
store = InMemoryVectorStore(LocalEmbeddings())
# 入库时为每段正文生成向量，并把向量和原文关联起来。
store.add_documents(documents)

question = "怎样给每个项目隔离依赖？"
expected_title = "Python 环境"
# 初次检索多取一些候选，增加预期段落进入候选列表的机会。
candidate_count = 8
# 重排会打印所有候选。top_k 只用来判断预期小节有没有进前三。
top_k = 3
# similarity_search() 将问题转成向量，返回按向量相似度排序的候选文档列表。
candidates = store.similarity_search(question, k=candidate_count)

print("问题：", question)
print("预期小节：", expected_title)
print("\n重排前（向量检索顺序）")
# texts 和 titles 一一对应，顺序与 candidates 相同。
texts = []
titles = []
for rank, document in enumerate(candidates, start=1):
    title = document.metadata["title"]
    titles.append(title)
    # 保留标题和正文，让重排模型可以一起读取两者。
    texts.append(f"{title}\n{document.page_content}")
    print(f"第 {rank} 名：{title}")

# 用支持中文的本地模型重新给同一批候选打分。
reranker = TextCrossEncoder("BAAI/bge-reranker-v2-m3-int8")
# rerank() 按输入顺序逐个产出分数。list() 把这些分数收集成列表。
scores = list(reranker.rerank(question, texts))
# zip() 把第一个标题配第一个分数，依次类推。strict=True 要求两边数量相同。
# dict() 把配对结果变成字典，后面可以用标题直接查分数。
scores_by_title = dict(zip(titles, scores, strict=True))
# sorted() 按每个标题对应的分数从高到低排序，原来的 titles 列表保留初次检索顺序。
reranked_titles = sorted(titles, key=scores_by_title.__getitem__, reverse=True)

print("\n重排后（重排模型打分顺序）")
for rank, title in enumerate(reranked_titles, start=1):
    print(f"第 {rank} 名：{title}，分数 {scores_by_title[title]:.3f}")

if expected_title in titles:
    # index() 返回从 0 开始的位置，加 1 得到排名。
    before_rank = titles.index(expected_title) + 1
    after_rank = reranked_titles.index(expected_title) + 1
    print(f"\n「{expected_title}」的名次：第 {before_rank} 名 → 第 {after_rank} 名")
    print(f"重排后是否进入前 {top_k} 名：", "是" if after_rank <= top_k else "否")
else:
    # 重排只给已有候选打分，漏掉的文档需要在初次检索阶段找回来。
    print(f"\n初次检索没有找到「{expected_title}」，这次重排无法把它补进来。")

# 历史练习结果（README 更新后名次可能变化）：使用同一批 8 个候选重排，「Python 环境」从第 7 名升到了第 2 名。
# 如果第一次只取 3 个候选，这段就不会参与重排。
