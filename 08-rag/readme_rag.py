"""供 README 问答和固定问题集共用的检索与回答流程。"""

# getenv：按名称读取环境变量，可以为模型名提供默认值。
from os import getenv
# Path：定位并读取仓库根目录的 README。
from pathlib import Path

# load_dotenv：读取根目录 .env 中的模型配置，已有环境变量优先。
from dotenv import load_dotenv
# TextEmbedding：使用 FastEmbed 将段落和问题转成向量。
from fastembed import TextEmbedding
# Document：将段落正文和来源信息放在同一个对象里。
from langchain_core.documents import Document
# Embeddings：规定向量库如何请求段落向量和问题向量。
from langchain_core.embeddings import Embeddings
# InMemoryVectorStore：在内存里保存向量和文档，并按相似度检索。
from langchain_core.vectorstores import InMemoryVectorStore
# ChatDeepSeek：通过 LangChain 调用 DeepSeek 对话模型。
from langchain_deepseek import ChatDeepSeek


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


def build_readme_rag() -> tuple[InMemoryVectorStore, ChatDeepSeek]:
    # 加载已有配置，只检查密钥是否存在，避免打印密钥。
    repository_root = Path(__file__).resolve().parent.parent
    load_dotenv(repository_root / ".env")
    if not getenv("DEEPSEEK_API_KEY"):
        raise SystemExit("请在根目录的 .env 配置 DEEPSEEK_API_KEY。")

    # ChatDeepSeek 会读取 DEEPSEEK_API_KEY，模型名继续沿用项目里的配置。
    llm = ChatDeepSeek(model=getenv("DEEPSEEK_MODEL", "deepseek-flash"))

    # 建好一次索引，交给调用方在多个问题之间复用。
    documents = read_sections(repository_root / "README.md")
    store = InMemoryVectorStore(LocalEmbeddings())
    store.add_documents(documents)
    return store, llm


# 返回检索出处列表和模型回答，调用方可以分别检查这两项。
def answer_question(
    store: InMemoryVectorStore, llm: ChatDeepSeek, question: str, k: int = 3
) -> tuple[list[str], str]:
    # 按相似度取出最多 k 段正文，并按顺序给来源编号。
    results = store.similarity_search(question, k=k)
    sources = []
    evidence_blocks = []
    for number, document in enumerate(results, start=1):
        source = f"{document.metadata['source']} / {document.metadata['title']}"
        sources.append(source)
        evidence_blocks.append(f"[{number}] {source}\n{document.page_content}")

    # 用空行隔开各段原文，让模型看到问题、资料和对应编号。
    evidence = "\n\n".join(evidence_blocks)
    prompt = (
        "请仅依据下列资料回答问题，并用 [编号] 标注支持答案的资料。\n"
        "若资料无法支持答案，请明确说「资料不足，无法回答」。\n\n"
        f"问题：{question}\n\n"
        f"资料：\n{evidence}"
    )
    # .text 读取模型消息的文字，sources 保留与引用编号一致的顺序。
    response = llm.invoke(prompt)
    return sources, response.text
