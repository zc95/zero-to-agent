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
    # None 表示还没看到标题，此时还没有可以接收正文的小节。
    current_section = None

    # read_text() 得到全文字符串。splitlines() 返回字符串列表，循环每次取其中一行。
    for line in document_path.read_text(encoding="utf-8").splitlines():
        # startswith() 接收一组前缀，任意一种开头都算标题。
        if line.startswith(("# ", "## ", "### ")):
            # split(" ", 1) 只切第一个空格，再用 [1] 取井号后面的标题。
            current_section = {"title": line.split(" ", 1)[1], "lines": []}
            sections.append(current_section)
        # 普通正文行归到最近的标题下，看到第一个标题之前的行会跳过。
        elif current_section is not None:
            current_section["lines"].append(line)

    documents = []
    for section in sections:
        # join() 把正文行列表用换行符连成一个字符串，strip() 去掉首尾空白。
        content = "\n".join(section["lines"]).strip()
        # 空字符串表示这个标题下没有正文，continue 直接开始处理下一个小节。
        if not content:
            continue

        # page_content 保存正文，metadata 保存文件名和标题，查询后可以一起取回。
        document = Document(
            page_content=content,
            metadata={"source": document_path.name, "title": section["title"]},
        )
        documents.append(document)

    return documents


# 用 FastEmbed 实现向量库要求的两个方法。一个给多段原文转向量，一个给单个问题转向量。
class LocalEmbeddings(Embeddings):
    # 创建 LocalEmbeddings 对象时会运行 __init__，并把加载好的模型保存在 self.model。
    def __init__(self) -> None:
        # 加载用于生成中文向量的嵌入模型。后续给段落和问题生成向量时都复用它。
        self.model = TextEmbedding("BAAI/bge-small-zh-v1.5")

    # 输入是一组文字，返回值是一组向量。每个向量用一个浮点数列表表示。
    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        # 每段文字生成一个向量。tolist() 将向量转成 Python 列表。
        vectors = []
        for vector in self.model.passage_embed(texts):
            vectors.append(vector.tolist())
        return vectors

    def embed_query(self, text: str) -> list[float]:
        # 一个问题只生成一个向量，用 next() 取出它。
        return next(self.model.query_embed(text)).tolist()


# 返回两个对象，分别供调用方检索 README 和生成答案。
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
    # 把本地嵌入模型交给向量库，后续存文档和查问题时都会用到。
    store = InMemoryVectorStore(LocalEmbeddings())
    # 入库时生成各段向量，并把向量和原文、出处关联起来。
    store.add_documents(documents)
    # 逗号把两个对象组成元组，调用方用 store, llm 一次接收。
    return store, llm


# 先查向量库得到原文，再把原文交给模型回答。第 05、06 节都用同一套流程。
def answer_question(
    store: InMemoryVectorStore, llm: ChatDeepSeek, question: str, k: int = 3
) -> tuple[list[str], str]:
    # 按相似度取出最多 k 段正文，并按顺序给来源编号。
    results = store.similarity_search(question, k=k)
    sources = []
    evidence_blocks = []
    # 检索出处和提示词里的片段使用同一套从 1 开始的编号。
    for number, document in enumerate(results, start=1):
        source = f"{document.metadata['source']} / {document.metadata['title']}"
        sources.append(source)
        # 把编号、出处和完整正文放进同一段资料，供模型选择引用。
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
    # 到这里才发送模型请求，传入的是问题和检索到的原文。
    response = llm.invoke(prompt)
    return sources, response.text
