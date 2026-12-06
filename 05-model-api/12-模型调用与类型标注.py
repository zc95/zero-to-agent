"""把模型调用封装成函数，并标注参数和返回值的类型。"""

# 运行前的依赖和密钥配置见 05-model-api/config/README.md。
# 在仓库根目录运行：.venv/bin/python '05-model-api/12-模型调用与类型标注.py'
# 本例发送两次模型请求，按实际用量计费。

# client：已配置的模型 API 客户端，用于发送请求；model：当前练习使用的模型名称。
from config.deepseek import client, model


# question: str 表示这个参数预期是字符串。
# -> str 表示函数预期返回字符串，冒号后面开始函数体。
def ask_model(question: str) -> str:
    # 每次调用函数时，使用传入的 question 发送一次请求。
    response = client.responses.create(model=model, input=question)
    # output_text 是模型回复的文本，return 将它交给函数的调用方。
    return response.output_text


# 在客户端保持打开时调用两次函数，结束后 with 负责关闭连接。
with client:
    first_answer = ask_model("用一句话解释 Python 列表。")
    second_answer = ask_model("用一句话解释 Python 字典。")

print("列表：", first_answer)
print("字典：", second_answer)

# 类型标注帮助阅读和静态检查，Python 不会仅凭标注自动校验参数。
# 练习结论：同一个函数接收不同问题，分别返回模型生成的文字。
