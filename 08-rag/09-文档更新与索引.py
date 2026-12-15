"""观察原文变化后，向量库里的检索结果如何更新。"""

# 在仓库根目录运行：.venv/bin/python '08-rag/09-文档更新与索引.py'
# 依赖沿用第 05 节。嵌入和检索在本机执行，不需要 DeepSeek 密钥。

# Document：用 page_content 保存要入库的正文。
from langchain_core.documents import Document
# InMemoryVectorStore：保存原文和向量，并按相似度查找文档。
from langchain_core.vectorstores import InMemoryVectorStore

# LocalEmbeddings：沿用前几节的本地嵌入模型，把正文和问题转成向量。
from readme_rag import LocalEmbeddings


# 用一句字符串模拟 README 里的旧正文。
document_text = "项目使用 Python 3.12。"
document = Document(page_content=document_text)

# 创建内存向量库，再把这段正文和它的向量存进去。
store = InMemoryVectorStore(LocalEmbeddings())
# 给这条记录指定一个固定 ID，更新时还会用到它。
document_id = "python-version"
store.add_documents([document], ids=[document_id])

# k=1 表示最多返回一条结果。results 是列表，用 [0] 取出第一条。
question = "项目使用哪个 Python 版本？"
results = store.similarity_search(question, k=1)
print("初次查询：", results[0].page_content)

# 模拟改了 README 原文。重新赋值只改变 document_text，向量库里仍存着入库时的正文和向量。
document_text = "项目使用 Python 3.13。"
print("修改后的原文：", document_text)

# 用同一个问题再查一次，观察更新索引前取出的正文。
results = store.similarity_search(question, k=1)
print("更新索引前查询：", results[0].page_content)

# 用修改后的正文创建新文档。同一个 ID 会让向量库替换该条记录的正文和向量。
updated_document = Document(page_content=document_text)
store.add_documents([updated_document], ids=[document_id])

results = store.similarity_search(question, k=1)
print("更新索引后查询：", results[0].page_content)

# 结果：原文改成 3.13 后，索引仍返回 3.12。用原 ID 重新入库后，索引返回 3.13。
