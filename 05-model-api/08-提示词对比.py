"""用固定样例对比两个提示词版本，并检查回答中的关键词。"""

# 运行前的依赖和密钥配置见 05-model-api/config/README.md。
# 在仓库根目录运行：.venv/bin/python '05-model-api/08-提示词对比.py'
# 两个版本各处理两个样例，再运行一次示例提示词，共发送五次请求，按实际用量计费。

# client：已配置的模型 API 客户端，用于发送请求；model：当前练习使用的模型名称。
from config.deepseek import client, model

# 每个样例保存相同结构的事实和需要检查的关键词。
# 两个版本都会收到相同的接口资料，这样便于观察任务要求的差异。
cases = [
    {"name": "查询任务", "details": "GET /tasks 查询任务列表，返回 JSON。", "keyword": "查询"},
    {"name": "删除任务", "details": "DELETE /tasks/{id} 删除指定任务，成功返回 204。", "keyword": "删除"},
]

# 三引号可写多行字符串。这里用一个示例向模型展示期望的回答格式。
example_prompt = """请按照下面的格式介绍接口：

示例：
接口：GET /users/{id}
用途：查询某个用户。

现在请介绍：DELETE /tasks/{id}，用途是删除指定任务。
"""


# 版本一和版本二使用相同资料。版本二额外要求一句话和指定格式。
with client:
    for case in cases:
        print(f"\n样例：{case['name']}")
        first_prompt = f"介绍以下接口：{case['details']}"
        second_prompt = f"用一句中文介绍以下接口，按‘接口：用途’的格式回答：{case['details']}"

        # 对同一条资料分别发送请求，读取两个版本的回答。
        first_response = client.responses.create(model=model, input=first_prompt)
        second_response = client.responses.create(model=model, input=second_prompt)

        print("版本一：", first_response.output_text)
        print("版本二：", second_response.output_text)

        # 这是简单的文字检查，只能判断关键词是否出现。
        # 描述是否正确、版本二是否符合格式要求，还要人工阅读回答。
        print("版本一包含关键词：", case["keyword"] in first_response.output_text)
        print("版本二包含关键词：", case["keyword"] in second_response.output_text)

    # 单独运行带示例的提示词，观察是否按给定格式回答。
    example_response = client.responses.create(model=model, input=example_prompt)
    print("\n示例提示词的回答：", example_response.output_text)
    print("包含接口标签：", "接口" in example_response.output_text)
    print("包含用途标签：", "用途" in example_response.output_text)

# 一次运行的结果：版本一回答很长，补充了样例资料中没有提供的信息。
# 版本二按「接口：用途」格式简短回答；两个版本的关键词检查均为 True。
# 关键词检查不能判断回答是否添加了未经证实的信息，仍需人工核对资料。
# 模型回答可能变化，后续可用更多固定样例和多次运行继续比较。
# 另外，带示例的提示词曾得到「接口」「用途」两行的 DELETE 接口说明。
