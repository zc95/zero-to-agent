"""用三条固定问题检查 README 问答的检索、引用和证据不足表现。"""

# 在仓库根目录运行：.venv/bin/python '08-rag/06-固定问题集检查.py'
# 沿用第 05 节的依赖和根目录 .env。每条问题向 DeepSeek 发送一次请求。

# findall：按固定样式找出回答中形如 [1] 的引用编号。
from re import findall

# build_readme_rag：准备索引和模型。answer_question：返回检索出处和回答。
from readme_rag import answer_question, build_readme_rag

# 每题依次写问题、预期来源和预期答案片段。None 表示资料中没有可引用的答案。
cases = [
    (
        "这个项目怎么创建 Python 虚拟环境？",
        "README.md / Python 环境",
        "python3.13 -m venv .venv",
    ),
    (
        "FastAPI 删除任务成功时返回哪个 HTTP 状态码？",
        "README.md / FastAPI",
        "204",
    ),
    (
        "这个项目线上服务的访问地址是什么？",
        None,
        "资料不足，无法回答",
    ),
]

# 只初始化一次。store 是 README 的向量库，llm 是负责生成回答的模型。
store, llm = build_readme_rag()
# 最后统计的是通过的题数。每题的检查条件都满足时，才加 1。
passed_count = 0
# enumerate() 从 1 开始给题目编号，括号里三个变量按位置接收这道题的数据。
for number, (question, expected_source, expected_text) in enumerate(cases, start=1):
    # 拿到候选出处和回答后，分别检查检索与生成结果。
    sources, answer = answer_question(store, llm, question)
    print(f"\n第 {number} 题：{question}")
    for rank, source in enumerate(sources, start=1):
        print(f"[{rank}] {source}")
    print("回答：", answer)

    # 用预期文字做简单检查。给出的答案片段或资料不足提示要出现在回答里。
    text_ok = expected_text in answer
    # 无答案题只检查是否出现约定的资料不足提示。
    if expected_source is None:
        print("资料不足提示：", "通过" if text_ok else "未通过")
        passed = text_ok
    else:
        # 预期小节出现在返回的来源列表中，就算检索命中。
        retrieval_ok = expected_source in sources

        # 从 [数字] 中取数字，再按本题的来源列表核对编号是否指向预期段落。
        citation_ok = False
        all_citations_valid = True
        # 方括号里的 [0-9]+ 匹配一个或多个数字。findall() 返回括号捕获到的数字文字，例如 "1"。
        for match in findall(r"\[([0-9]+)\]", answer):
            rank = int(match)
            if rank < 1 or rank > len(sources):
                all_citations_valid = False
            # 引用从 1 开始，Python 列表下标从 0 开始，所以要减 1。
            elif sources[rank - 1] == expected_source:
                citation_ok = True

        # 例如有 3 个来源时，[1] 到 [3] 有对应原文，[4] 没有。
        # 至少有一个引用指向预期小节，并且所有识别到的编号都有效，引用检查才通过。
        citation_ok = citation_ok and all_citations_valid
        print("检索命中：", "通过" if retrieval_ok else "未通过")
        print("引用指向预期来源：", "通过" if citation_ok else "未通过")
        print("预期答案片段：", "通过" if text_ok else "未通过")
        passed = retrieval_ok and citation_ok and text_ok

    if passed:
        passed_count += 1

print(f"\n通过 {passed_count}/{len(cases)} 题。")

# 练习结论：真实模型请求通过 3/3 题。前两题命中预期来源，引用和答案片段均通过。
# 第三题没有找到线上访问地址的依据，模型明确提示资料不足。
