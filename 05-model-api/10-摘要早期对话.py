"""用摘要保留早期信息，再将摘要和近期对话一起发送给模型。"""

# 运行前的依赖和密钥配置见 05-model-api/config/README.md。
# 在仓库根目录运行：.venv/bin/python '05-model-api/10-摘要早期对话.py'
# 本例发送两次模型请求，按实际用量计费。

# client：已配置的模型 API 客户端，用于发送请求；model：当前练习使用的模型名称。
from config.deepseek import client, model

# 第一轮是较早的对话；后面两轮模拟已经发生的近期对话。
early_history = [
    {"role": "user", "content": "我叫小明。"},
    {"role": "assistant", "content": "你好，小明！"},
]
recent_history = [
    {"role": "user", "content": "我正在学习 Python。"},
    {"role": "assistant", "content": "Python 很适合入门。"},
    {"role": "user", "content": "我正在学习模型 API。"},
    {"role": "assistant", "content": "我们可以从发送请求开始。"},
]

with client:
    # 第一次请求让模型根据早期对话生成摘要。
    # 列表相加后，摘要要求和早期历史都会发送给模型。
    summary_messages = [
        {"role": "system", "content": "请用一句话总结对话中的重要信息，不要编造。"}
    ] + early_history
    summary_response = client.responses.create(model=model, input=summary_messages)
    summary = summary_response.output_text
    print("早期对话摘要：", summary)

    # 第二次请求用摘要代替早期原文，并保留最近两轮和新的问题。
    # 摘要可能遗漏或写错内容，运行后要先检查摘要是否保留了姓名。
    messages = (
        [
            {"role": "system", "content": "请根据提供的对话信息，用简单中文回答。"},
            {"role": "user", "content": f"早期对话摘要：{summary}"},
        ]
        + recent_history
        + [{"role": "user", "content": "我叫什么？我最近在学习什么？请简短回答。"}]
    )
    response = client.responses.create(model=model, input=messages)
    print("模型回答：", response.output_text)

# 练习结论：摘要保留了早期姓名，近期对话提供了学习模型 API 的信息。
# 这次回答结合了两部分内容；摘要可能遗漏或写错信息，需要检查。
