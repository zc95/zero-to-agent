"""对比提示词，并练习用示例说明期望的回答格式。"""

# 运行前的依赖和密钥配置见 05-model-api/config/README.md。
# 在仓库根目录运行：.venv/bin/python '05-model-api/08-提示词对比.py'
# 此脚本会向模型发送三次请求，按实际用量计费。

from config.deepseek import client, model

# 前两个提示词讨论同一个接口，方便比较背景和格式要求对回答的影响。
first_prompt = "介绍一下 GET /tasks 接口。"
second_prompt = "介绍 GET /tasks 接口：它从 PostgreSQL 查询任务列表并返回 JSON。请用一句中文回答。"

# 三引号可写多行字符串。这里用一个示例向模型展示期望的回答格式。
example_prompt = """请按照下面的格式介绍接口：

示例：
接口：GET /users/{id}
用途：查询某个用户。

现在请介绍：DELETE /tasks/{id}，用途是删除指定任务。
"""

with client:
    # 三次都是独立请求，不会自动携带其他请求的消息。
    first_response = client.responses.create(model=model, input=first_prompt)
    print("提示词一的回答：", first_response.output_text)

    second_response = client.responses.create(model=model, input=second_prompt)
    print("提示词二的回答：", second_response.output_text)

    example_response = client.responses.create(model=model, input=example_prompt)
    print("示例提示词的回答：", example_response.output_text)

# 用同一组关键词检查前两个回答。lower() 用于忽略英文大小写。
# 关键词出现不代表描述正确，仍需人工阅读回答。
print("\n关键词检查：")
for name, response in [("提示词一", first_response), ("提示词二", second_response)]:
    answer = response.output_text.lower()
    print(f"{name}包含 PostgreSQL：", "postgresql" in answer)
    print(f"{name}包含 JSON：", "json" in answer)

# 示例提示词另外检查格式标签，并由人工判断接口和用途是否正确。
print("示例回答包含接口：", "接口" in example_response.output_text)
print("示例回答包含用途：", "用途" in example_response.output_text)

# 本次观察：简单提问得到较长回答，补充接口背景和一句话要求后回答更简洁。
# 提供示例后，模型按「接口」「用途」两行介绍了 DELETE /tasks/{id}。
# 关键词检查只能判断文字是否出现，还要人工确认内容和格式是否正确。
# 模型回答可能变化，需要用固定问题多次比较，才能更可靠地评估提示词。
