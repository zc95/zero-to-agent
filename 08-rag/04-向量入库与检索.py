"""将 README 小节存入内存向量索引，再按问题检索。"""

# 首次运行前安装依赖：.venv/bin/python -m pip install fastembed langchain-core
# 在仓库根目录运行：.venv/bin/python '08-rag/04-向量入库与检索.py'
# 首次使用嵌入模型时需要下载文件，向量计算和查询在本机完成。

# Path：定位并读取仓库根目录的 README。
from pathlib import Path

# TextEmbedding：使用 FastEmbed 将段落和问题转成向量。
from fastembed import TextEmbedding
# Document：将段落正文和来源信息放在同一个对象里。
from langchain_core.documents import Document
# Embeddings：规定向量库如何请求段落向量和问题向量。
from langchain_core.embeddings import Embeddings
# InMemoryVectorStore：在内存里保存向量和文档，并按相似度检索。
from langchain_core.vectorstores import InMemoryVectorStore


# 将上一节的切分规则封装成函数，返回可直接交给向量库的文档对象。
def read_sections(document_path: Path) -> list[Document]:
    sections = []
    current_section = None

    for line in document_path.read_text(encoding="utf-8").splitlines():
        if line.startswith(("# ", "## ", "### ")):
            current_section = {"title": line.split(" ", 1)[1], "lines": []}
            sections.append(current_section)
        elif current_section is not None:
            current_section["lines"].append(line)

    documents = []
    for section in sections:
        content = "\n".join(section["lines"]).strip()
        if not content:
            continue

        # page_content 保存正文，metadata 保存文件名和标题，查询后可以一起取回。
        document = Document(
            page_content=content,
            metadata={"source": document_path.name, "title": section["title"]},
        )
        documents.append(document)

    return documents


# 让上一节用过的 FastEmbed 模型提供 LangChain 向量库要求的两个方法。
class LocalEmbeddings(Embeddings):
    def __init__(self) -> None:
        self.model = TextEmbedding("BAAI/bge-small-zh-v1.5")

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        # 每段文字生成一个向量。tolist() 将向量转成 Python 列表。
        vectors = []
        for vector in self.model.passage_embed(texts):
            vectors.append(vector.tolist())
        return vectors

    def embed_query(self, text: str) -> list[float]:
        # 一个问题只生成一个向量，用 next() 取出它。
        return next(self.model.query_embed(text)).tolist()


document_path = Path(__file__).resolve().parent.parent / "README.md"
documents = read_sections(document_path)

# 入库：add_documents() 会调用 embed_documents()，保存生成的向量、原文和来源。
store = InMemoryVectorStore(LocalEmbeddings())
store.add_documents(documents)
print(f"已入库 {len(documents)} 个 README 片段。")

# 查询：向量库调用 embed_query()，然后按余弦相似度找到最多 3 个片段。
# 相似度越大越靠前。分数用于排序，不能直接当作回答正确率。
question = "怎样给项目创建独立的 Python 虚拟环境？"
# similarity_search_with_score() 按问题查找相似片段，并返回每个片段的分数。
# k=3 表示最多取 3 个。results 是列表，每一项都是 (文档对象, 相似度分数)。
results = store.similarity_search_with_score(question, k=3)
print("问题：", question)

for rank, (document, score) in enumerate(results, start=1):
    print(f"\n第 {rank} 名，相似度 {score:.3f}")
    print(f"来源：{document.metadata['source']} / {document.metadata['title']}")
    print("正文预览：", document.page_content[:120])

# 练习结论：本次入库 15 个 README 片段，查询虚拟环境时「Python 环境」排第一。
# 前三名也有与问题关系不大的片段，因此还要检查原文能否支持回答。
