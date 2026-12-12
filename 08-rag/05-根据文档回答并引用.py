"""检索 README 片段，让模型根据原文回答并标明出处。"""

# 在仓库根目录运行：.venv/bin/python '08-rag/05-根据文档回答并引用.py'
# 首次安装：.venv/bin/python -m pip install fastembed langchain-core langchain-deepseek python-dotenv
# 密钥配置沿用 07-agent-langchain/config/README.md 的根目录 .env。
# 向量检索在本机完成，每个问题会把找到的片段发给 DeepSeek 生成回答。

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


# 加载已有配置，只检查密钥是否存在，避免打印密钥。
repository_root = Path(__file__).resolve().parent.parent
load_dotenv(repository_root / ".env")
if not getenv("DEEPSEEK_API_KEY"):
    raise SystemExit("请在根目录的 .env 配置 DEEPSEEK_API_KEY。")

# ChatDeepSeek 会读取 DEEPSEEK_API_KEY，模型名继续沿用项目里的配置。
llm = ChatDeepSeek(model=getenv("DEEPSEEK_MODEL", "deepseek-flash"))

# 只建一次索引，下面两个问题共用它。
documents = read_sections(repository_root / "README.md")
store = InMemoryVectorStore(LocalEmbeddings())
store.add_documents(documents)

# 第一题的答案在 README 里，第二题没有明确的文档依据。
questions = [
    "这个项目怎么创建 Python 虚拟环境？",
    "这个项目线上服务的访问地址是什么？",
]

for question in questions:
    print("\n问题：", question)

    # similarity_search() 返回排序后的文档列表，k=3 表示最多取 3 段。
    results = store.similarity_search(question, k=3)

    # 把每段原文和出处编号。模型可在回答里引用 [1]、[2] 这样的编号。
    evidence_blocks = []
    print("检索到的来源：")
    for number, document in enumerate(results, start=1):
        source = f"{document.metadata['source']} / {document.metadata['title']}"
        print(f"[{number}] {source}")
        evidence_blocks.append(f"[{number}] {source}\n{document.page_content}")

    # join() 把候选片段拼成一段文本，片段之间空一行。
    evidence = "\n\n".join(evidence_blocks)
    prompt = (
        "请仅依据下列资料回答问题，并用 [编号] 标注支持答案的资料。\n"
        "若资料无法支持答案，请明确说「资料不足，无法回答」。\n\n"
        f"问题：{question}\n\n"
        f"资料：\n{evidence}"
    )

    # invoke() 把问题和候选材料发送给模型。content 是生成的回答。
    response = llm.invoke(prompt)
    print("模型回答：", response.content)

# 练习结论：第一题给出了创建虚拟环境的命令，引用 [1] 对应 README 的「Python 环境」。
# 第二题虽然检索到了候选片段，但没有线上地址的依据，模型说明资料不足。
