"""通过两次模型请求，练习保存和发送对话历史。"""

# 运行前的依赖和密钥配置见 05-model-api/config/README.md。
# 在仓库根目录运行：.venv/bin/python '05-model-api/03-多轮对话.py'

# 导入本目录公共配置中创建的客户端和模型名。
# client：已配置的模型 API 客户端，用于发送请求；model：当前练习使用的模型名称。
from config.deepseek import client, model

# 消息列表按时间顺序保存对话，第一轮先放入用户的自我介绍。
messages = [{"role": "user", "content": "我叫小明，请用一句话跟我打招呼。"}]

with client:
    # 第一次请求发送当前的 messages，里面只有用户的自我介绍。
    first_response = client.responses.create(model=model, input=messages)
    print("第一轮模型回复：", first_response.output_text)

    # append() 在列表末尾添加一条消息。assistant 表示模型的回复。
    # first_response.output_text 是第一轮实际生成的文本。
    messages.append({"role": "assistant", "content": first_response.output_text})

    # 把用户的追问追加到列表末尾，前两条消息仍然保留。
    messages.append({"role": "user", "content": "我刚才说我叫什么？请简短回答。"})

    # 第二次请求发送整个列表，包含自我介绍、模型回复和新的问题。
    second_response = client.responses.create(model=model, input=messages)
    print("第二轮模型回复：", second_response.output_text)
