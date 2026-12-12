"""使用 LangChain 的 DeepSeek 组件向模型提问。"""

# 运行前的依赖和密钥配置见 07-agent-langchain/config/README.md。
# 在仓库根目录运行：.venv/bin/python '07-agent-langchain/06-LangChain调用模型.py'
# 本例发送一次模型请求，按实际用量计费。

# ChatDeepSeek：LangChain 提供的 DeepSeek 对话模型接入类。
from langchain_deepseek import ChatDeepSeek

# api_key：已配置的密钥；model：模型名称，这里用 model_name 作为别名。
from config.deepseek import api_key, model as model_name

# 创建模型对象。model 指定使用哪个模型，api_key 用于连接 DeepSeek API。
# 这里创建对象时还没有发送问题。
llm = ChatDeepSeek(model=model_name, api_key=api_key)

# 给模型的问题。可以修改这里，再运行观察不同的回答。
question = "用一句简单的中文解释 LangChain 有什么用途。"

# invoke() 发送问题，并等待模型返回；它类似之前使用的 create()。
response = llm.invoke(question)

# content 是 LangChain 返回消息中的内容；本例请模型返回文字。
print("模型回答：", response.content)

# 练习结论：ChatDeepSeek 创建模型对象，invoke() 发送问题并返回模型消息。
