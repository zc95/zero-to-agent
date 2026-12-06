"""向 DeepSeek Responses API 用消息列表发送一次请求，打印模型的回复。"""

# 运行前的依赖和密钥配置见 05-model-api/config/README.md。
# 在仓库根目录运行：.venv/bin/python '05-model-api/02-消息格式.py'

# 导入本目录公共配置中创建的客户端和模型名。
# client：已配置的模型 API 客户端，用于发送请求；model：当前练习使用的模型名称。
from config.deepseek import client, model

# messages 是 Python 列表，方括号 [] 里按顺序放两条消息。
# 每条消息是字典，用花括号 {} 表示，类似 JavaScript 的对象。
# role 和 content 是 DeepSeek Responses API 规定的消息字段，不是自定义名称。
# role 表示消息角色，content 表示消息内容。
# 字段和可选角色见 https://api-docs.deepseek.com/zh-cn/api/create-response/
messages = [
    {"role": "system", "content": "你是一名 Python 老师，请用简单中文回答。"},
    {"role": "user", "content": "用一句话解释 Python 的字典是什么。"},
]

# 使用完客户端后，with 会关闭连接。
with client:
    # 真正的网络请求发生在 create()。model= 和 input= 是关键字参数，
    # 参数名说明每个值的用途，写法类似给 JavaScript 函数传配置对象。
    # 这是同步调用，程序等到 API 返回响应或请求报错后才继续。
    response = client.responses.create(model=model, input=messages)

# response 是响应对象。output_text 是 SDK 提供的属性，把输出里的文本拼在一起。
# 点号用来读取属性，写法类似 JavaScript 的 response.output_text。
print(response.output_text)
