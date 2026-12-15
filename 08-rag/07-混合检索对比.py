"""对比关键词、向量和混合检索能否把预期段落排进前三。"""

# 在仓库根目录运行：.venv/bin/python '08-rag/07-混合检索对比.py'
# 依赖沿用第 05 节。嵌入和检索在本机执行，不需要 DeepSeek 密钥。

# Path：定位仓库根目录的 README。
from pathlib import Path

# InMemoryVectorStore：在内存中保存文档向量并查询相似片段。
from langchain_core.vectorstores import InMemoryVectorStore

# LocalEmbeddings：生成本地向量。read_sections：读取并按标题切分 README。
from readme_rag import LocalEmbeddings, read_sections


# 每条样例依次保存问题、关键词列表和预期小节。关键词提前写好，方便看懂匹配过程。
cases = [
    ("README 里哪一节提到了 SSE？", ["SSE"], "项目实践与交互"),
    ("怎样给每个项目隔离依赖？", ["隔离依赖"], "Python 环境"),
    ("怎么边生成回答边把内容发给前端？", ["边生成", "前端"], "项目实践与交互"),
]

# __file__ 是当前脚本路径。resolve() 取得绝对路径，两次 parent 回到仓库根目录。
document_path = Path(__file__).resolve().parent.parent / "README.md"
# 读取 README 并按标题切开。每个文档对象都有正文和小节标题。
documents = read_sections(document_path)
# 创建一个内存向量库，把本地嵌入模型交给它。
store = InMemoryVectorStore(LocalEmbeddings())
# 给每段正文生成向量，并把向量、正文和来源一起存入库中。
store.add_documents(documents)
# 三种方法都最多展示前 3 个小节，便于用相同标准对比。
top_k = 3

# 分别记录三个方法命中了几道题。命中一次，只给对应的方法加 1。
hit_counts = {"关键词": 0, "向量": 0, "混合": 0}
# 每道题对应三个值，按位置赋给问题、关键词列表和预期标题。
for question, keywords, expected_title in cases:
    # 关键词检索按命中的关键词数量排名。casefold() 让英文匹配忽略大小写。
    keyword_scores = {}
    for document in documents:
        title = document.metadata["title"]
        # 把标题和正文合在一起查找。文本和关键词都用 casefold() 统一大小写。
        text = f"{title}\n{document.page_content}".casefold()
        matches = 0
        for keyword in keywords:
            if keyword.casefold() in text:
                matches += 1
        if matches > 0:
            keyword_scores[title] = matches

    # sorted() 用 key 指定排序依据，这里查出标题对应的命中数，从大到小排序。
    # __getitem__ 会按标题从字典中取分数，相当于 keyword_scores[title]。[:top_k] 只取前 3 项。
    keyword_titles = sorted(keyword_scores, key=keyword_scores.__getitem__, reverse=True)[:top_k]

    vector_titles = []
    # 向量库会把问题转成向量，再返回最相似的文档。k 决定最多返回几段。
    for document in store.similarity_search(question, k=top_k):
        vector_titles.append(document.metadata["title"])

    # 混合检索按两边的名次计分。第 1 名得 1 分，第 2 名得 1/2 分，以此类推。
    # 同一标题出现在两边时分数相加，只保留一份。这个 README 的小节标题各不相同。
    hybrid_scores = {}
    for titles in (keyword_titles, vector_titles):
        for rank, title in enumerate(titles, start=1):
            # get(title, 0.0) 读取已有分数。第一次看到该标题时从 0 开始累加。
            hybrid_scores[title] = hybrid_scores.get(title, 0.0) + 1 / rank

    # 按累加后的名次分数降序排序，截取前三。
    hybrid_titles = sorted(hybrid_scores, key=hybrid_scores.__getitem__, reverse=True)[:top_k]

    print(f"\n问题：{question}")
    print("预期小节：", expected_title)
    rankings = {"关键词": keyword_titles, "向量": vector_titles, "混合": hybrid_titles}
    for label, titles in rankings.items():
        # 候选列表里出现预期标题就算命中，排在第几名都可以。
        hit = expected_title in titles
        if hit:
            hit_counts[label] += 1
        print(
            f"{label}前三：",
            " / ".join(titles) if titles else "无匹配",
            "（命中）" if hit else "（未命中）",
        )

print("\n前三名命中题数")
for label, count in hit_counts.items():
    print(f"{label}：{count}/{len(cases)}")

# 练习结论：本次前三名命中题数为关键词 2/3、向量 1/3、混合 2/3。
# SSE 题由关键词找回，合并后进入前三。隔离依赖题两路都没命中，合并后仍未命中。
