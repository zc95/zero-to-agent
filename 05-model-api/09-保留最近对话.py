"""保留系统消息和最近两轮对话，练习控制发送给模型的历史。"""

# 在仓库根目录运行：.venv/bin/python '05-model-api/09-保留最近对话.py'
# 本例只处理本地列表，不会调用模型 API。

# system 单独保存，因为它是我们希望每次请求都携带的行为要求。
system_message = {"role": "system", "content": "请用简单中文回答。"}

# 这里的一轮是用户的一条消息和模型的一条回复。
# 历史按时间从早到晚排列，方便从列表末尾取最近的消息。
history = [
    {"role": "user", "content": "我叫小明。"},
    {"role": "assistant", "content": "你好，小明！"},
    {"role": "user", "content": "我正在学习 Python。"},
    {"role": "assistant", "content": "Python 很适合入门。"},
    {"role": "user", "content": "我正在学习模型 API。"},
    {"role": "assistant", "content": "我们可以从发送请求开始。"},
]

# [-4:] 取列表末尾四条消息，也就是这个例子中的最近两轮。
# 这里假定每轮恰好两条，真实对话可能有工具消息，需要按实际结构处理。
recent_history = history[-4:]

# [system_message] 创建一个只含系统消息的列表。
# 列表相加会生成新列表，顺序是系统消息在前，近期对话在后。
messages = [system_message] + recent_history

print("原有历史消息数：", len(history))
print("准备发送的消息：")
for message in messages:
    print(f"{message['role']}：{message['content']}")

# 注意：最早的姓名没有放进 messages，模型仅凭这份消息无法知道姓名。
# 截断可缩短输入，但也可能丢失重要信息。

