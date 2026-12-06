"""将 JSON 格式的字符串转换为 Python 字典并读取字段。"""

# 在仓库根目录运行：.venv/bin/python '06-tool-calling/01-读取JSON结果.py'
# 本例使用预先准备的示例文字，不会调用模型 API。

# json 是 Python 标准库，提供 JSON 字符串和 Python 数据之间的转换。
import json

# 模拟模型返回的 JSON 文字：任务标题和是否完成。
# JSON 的 false 是布尔值，表示任务未完成。
result_text = '{"title": "学习 Python", "done": false}'

# loads() 将 JSON 格式的字符串解析为 Python 对象。
# 这里外层是 JSON 对象，所以得到 Python 字典；JSON 的 false 对应 Python 的 False。
task = json.loads(result_text)

# 字典使用方括号和字段名读取对应的值，类似 JavaScript 的 task["title"]。
print("任务标题：", task["title"])
print("是否完成：", task["done"])
print("解析后的类型：", type(task))

# 练习结论：合法 JSON 对象可解析为 Python 字典；格式错误时会抛出 JSONDecodeError。
# json.loads() 只负责解析，字段是否符合业务要求需要进一步验证。
