"""向 DeepSeek Responses API 用消息列表发送一次请求，打印模型的回复。"""

# 运行前请先完成 01-第一次调用模型.py 开头的环境配置。
# 在仓库根目录运行本练习。
# .venv/bin/python '05-model-api/02-消息格式.py'

import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

# __file__ 是当前脚本的路径，parent.parent 指向仓库根目录。
# 从根目录 .env 读取配置到环境变量，已有的系统环境变量默认优先。
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

# 环境变量是启动程序时传入的配置。先检查密钥，方便在缺少配置时定位问题。
# os.getenv() 在变量未设置时默认返回 None。SystemExit 会打印提示并结束脚本。
if not os.getenv("DEEPSEEK_API_KEY"):
    raise SystemExit("请先配置 DEEPSEEK_API_KEY，操作见 01-第一次调用模型.py 开头。")

# getenv() 的第二个参数是变量未设置时的默认值。
# 设置 DEEPSEEK_MODEL 可以换成当前 API 项目有权使用的模型。
model = os.getenv("DEEPSEEK_MODEL", "deepseek-flash")

# messages 是 Python 列表，方括号 [] 里按顺序放两条消息。
# 每条消息是字典，用花括号 {} 表示，类似 JavaScript 的对象。
# role 和 content 是 DeepSeek Responses API 规定的消息字段，不是自定义名称。
# role 表示消息角色，content 表示消息内容。
# 字段和可选角色见 https://api-docs.deepseek.com/zh-cn/api/create-response/
messages = [
    {"role": "system", "content": "你是一名 Python 老师，请用简单中文回答。"},
    {"role": "user", "content": "用一句话解释 Python 的字典是什么。"},
]

# OpenAI SDK 支持兼容的 API。显式传入 DeepSeek 密钥和服务地址。
# 进入 with 后，as client 给客户端起名。离开 with 时会关闭客户端连接。
with OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"), base_url="https://api.deepseek.com"
) as client:
    # 真正的网络请求发生在 create()。model= 和 input= 是关键字参数，
    # 参数名说明每个值的用途，写法类似给 JavaScript 函数传配置对象。
    # 这是同步调用，程序等到 API 返回响应或请求报错后才继续。
    response = client.responses.create(model=model, input=messages)

# response 是响应对象。output_text 是 SDK 提供的属性，把输出里的文本拼在一起。
# 点号用来读取属性，写法类似 JavaScript 的 response.output_text。
print(response.output_text)
