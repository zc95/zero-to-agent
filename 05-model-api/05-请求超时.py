"""为模型请求设置超时，并在发生超时时显示提示。"""

# 运行前的依赖和密钥配置见 05-model-api/config/README.md。
# 在仓库根目录运行：.venv/bin/python '05-model-api/05-请求超时.py'

# APITimeoutError：表示模型 API 请求超时的错误。
from openai import APITimeoutError

# client：已配置的模型 API 客户端，用于发送请求；model：当前练习使用的模型名称。
from config.deepseek import client, model

# timeout 是请求等待的超时设置，单位是秒。
# 这里设置 30 秒，方便正常观察模型回复。
timeout_seconds = 30.0

with client:
    try:
        # with_options() 为这次调用设置超时和重试次数，不修改公共配置。
        # max_retries=0 关闭 SDK 的自动重试，便于观察一次请求的超时。
        response = client.with_options(timeout=timeout_seconds, max_retries=0).responses.create(
            model=model,
            input="用一句话解释什么是请求超时。",
        )
        print("模型回复：", response.output_text)
    except APITimeoutError:
        # SDK 在请求超时时抛出 APITimeoutError，由这里捕获并显示提示。
        print("请求超时，请检查网络或调整超时时间后再试。")
