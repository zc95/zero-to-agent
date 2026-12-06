"""调用模型并查看本次请求的 Token 用量。"""

# 运行前的依赖和密钥配置见 05-model-api/config/README.md。
# 在仓库根目录运行：.venv/bin/python '05-model-api/06-查看Token用量.py'

# client：已配置的模型 API 客户端，用于发送请求；model：当前练习使用的模型名称。
from config.deepseek import client, model

# prompt 是本次发送给模型的输入文字。
prompt = "用一句话说明 Python 的字典有什么用途。"

with client:
    # 发送一次请求；服务端会在响应中附带本次请求的用量统计。
    response = client.responses.create(model=model, input=prompt)

# output_text 是模型给出的文字回复。
print("模型回复：", response.output_text)

# usage 是用量对象。某些响应可能不含用量，所以先检查它是否为 None。
usage = response.usage
if usage is None:
    print("本次响应没有返回 Token 用量。")
else:
    # input_tokens 是输入用量，output_tokens 是输出用量。
    # total_tokens 是两者之和。思考 Token 包含在输出用量中。
    print("输入 Token：", usage.input_tokens)
    print("输出 Token：", usage.output_tokens)
    print("总 Token：", usage.total_tokens)
