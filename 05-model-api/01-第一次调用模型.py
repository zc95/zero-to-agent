"""向 DeepSeek Responses API 发送一次文本请求，打印模型的回复。"""

# 运行前的依赖和密钥配置见 05-model-api/config/README.md。
# 在仓库根目录运行：.venv/bin/python '05-model-api/01-第一次调用模型.py'

# 从 config/deepseek.py 导入已配置的客户端和模型名。
# client：已配置的模型 API 客户端，用于发送请求；model：当前练习使用的模型名称。
from config.deepseek import client, model

# prompt 是发给模型的任务和背景信息。
prompt = "用一句中文说明 FastAPI 中的 GET /tasks 接口有什么用途。"

# 使用完客户端后，with 会关闭连接。
with client:
    # 真正的网络请求发生在 create()。model= 和 input= 是关键字参数，
    # 参数名说明每个值的用途，写法类似给 JavaScript 函数传配置对象。
    # 这是同步调用，程序等到 API 返回响应或请求报错后才继续。
    response = client.responses.create(model=model, input=prompt)

# response 是响应对象。output_text 是 SDK 提供的属性，把输出里的文本拼在一起。
# 点号用来读取属性，写法类似 JavaScript 的 response.output_text。
print(response.output_text)
