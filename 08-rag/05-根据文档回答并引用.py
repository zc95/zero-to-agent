"""检索 README 片段，让模型根据原文回答并标明出处。"""

# 在仓库根目录运行：.venv/bin/python '08-rag/05-根据文档回答并引用.py'
# 首次安装：.venv/bin/python -m pip install fastembed langchain-core langchain-deepseek python-dotenv
# 密钥配置沿用 07-agent-langchain/config/README.md 的根目录 .env。
# 向量检索在本机完成，每个问题会把找到的片段发给 DeepSeek 生成回答。

# build_readme_rag：准备索引和模型。answer_question：返回检索出处和回答。
from readme_rag import answer_question, build_readme_rag

# 只初始化一次。store 是 README 的向量库，llm 是负责生成回答的模型。
store, llm = build_readme_rag()

# 第一题的答案在 README 里，第二题没有明确的文档依据。
questions = [
    "这个项目怎么创建 Python 虚拟环境？",
    "这个项目线上服务的访问地址是什么？",
]

for question in questions:
    print("\n问题：", question)
    # 一次拿到两个返回值，sources 是按检索顺序排列的出处，answer 是回答文字。
    sources, answer = answer_question(store, llm, question)
    print("检索到的来源：")
    # 从 1 开始给出处编号，让终端里的编号和回答中的引用对应。
    for number, source in enumerate(sources, start=1):
        print(f"[{number}] {source}")
    print("模型回答：", answer)

# 练习结论：第一题给出了创建虚拟环境的命令，引用 [1] 对应 README 的「Python 环境」。
# 第二题虽然检索到了候选片段，但没有线上地址的依据，模型说明资料不足。
