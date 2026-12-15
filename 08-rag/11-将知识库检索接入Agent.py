"""把 README 的向量检索封装成 Agent 可以调用的工具。"""

# 在仓库根目录运行：.venv/bin/python '08-rag/11-将知识库检索接入Agent.py'

# 沿用第 05 节的根目录 .env，以及第 07 章的 LangChain 依赖。

# create_agent 把模型和可用工具交给同一个 Agent。
from langchain.agents import create_agent
# tool 把普通函数注册成 LangChain 工具。
from langchain_core.tools import tool

# build_readme_rag 一次准备好 README 向量库和 DeepSeek 模型。
from readme_rag import build_readme_rag


store, llm = build_readme_rag()


# LangChain 用函数签名描述参数，用函数文档字符串描述工具用途。
@tool
def search_readme(question: str) -> str:
    """检索项目 README，返回最相关的小节正文和出处。"""
    # 先只取一条结果，方便看清这个函数返回了什么。
    results = store.similarity_search(question, k=1)
    result = results[0]
    # 元数据里保存了文件名和小节标题，正文在 page_content 里。
    source = f"{result.metadata['source']} / {result.metadata['title']}"
    print("工具收到的问题：", question)
    print("工具找到的来源：", source)
    return f"来源：{source}\n正文：{result.page_content}"


# 系统提示词告诉 Agent，遇到项目文档问题时应先查 README。
agent = create_agent(
    model=llm,
    tools=[search_readme],
    system_prompt="遇到本项目的问题，先用 search_readme 查 README，再根据查到的内容回答并注明来源。",
)

question = "这个项目怎么创建 Python 虚拟环境？"
print("用户问题：", question)
# invoke() 跑完整个流程。最后一条消息是模型根据工具结果生成的回答。
result = agent.invoke({"messages": [{"role": "user", "content": question}]})
print("Agent 回答：", result["messages"][-1].text)

# 结果：Agent 改写了问题并调用检索工具，最后根据「Python 环境」小节回答并注明出处。
