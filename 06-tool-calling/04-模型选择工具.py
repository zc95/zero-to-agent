"""向模型声明查询任务的工具，观察模型提出的工具调用。"""

# 运行前的依赖和密钥配置见 06-tool-calling/config/README.md。
# 在仓库根目录运行：.venv/bin/python '06-tool-calling/04-模型选择工具.py'
# 本例发送一次模型请求，按实际用量计费。

# 从本章配置导入客户端和模型名，供下面发送请求。
# client：已配置的模型 API 客户端，用于发送请求；model：当前练习使用的模型名称。
from config.deepseek import client, model

# tools 告诉模型有哪些工具可以选择，以及每个工具需要哪些参数。
# 这里先只定义工具说明，还没有编写和执行查询函数。
tools = [
    {
        # type="function" 表示这是一个函数工具。
        "type": "function",
        # name 是我们给工具起的名称，后续由程序根据名称找到对应函数。
        "name": "get_task_status",
        # description 告诉模型工具有什么用途，帮助它决定何时使用。
        "description": "根据任务编号查询任务的完成状态。",
        # parameters 用 JSON Schema 描述工具接收的参数结构。
        "parameters": {
            # object 表示所有参数作为一个对象传入，类似 Python 字典。
            "type": "object",
            # properties 列出参数对象可以包含的字段。
            "properties": {
                # task_id 是我们自定义的字段名；integer 要求它是整数。
                # description 向模型说明这个字段表示什么。
                "task_id": {"type": "integer", "description": "需要查询的任务编号"}
            },
            # required 列出必填字段。这里调用工具时必须提供 task_id。
            "required": ["task_id"],
            # False 禁止参数对象包含 properties 中未声明的额外字段。
            # 例如 {"task_id": 7, "other": 1} 包含额外字段，不符合此规则。
            "additionalProperties": False,
        },
    }
]

with client:
    # 工具说明和用户问题一起发送；模型可以选择提出工具调用。
    response = client.responses.create(
        model=model,
        input="请调用工具查询编号为 7 的任务是否完成。",
        tools=tools,
    )

# output 可能包含不同类型的内容。只读取 function_call 类型的工具调用。
found_tool_call = False
# for 依次检查每个输出项；item 是当前取出的那一项。
for item in response.output:
    if item.type == "function_call":
        found_tool_call = True
        print("工具名称：", item.name)
        print("调用参数：", item.arguments)

# 模型也可能没有选择工具，此时打印文本回复，方便观察结果。
if not found_tool_call:
    print("模型没有提出工具调用。")
    print("模型回复：", response.output_text)

# 练习结论：模型提出调用 get_task_status，并给出了任务编号 task_id=7。
# 本例只观察调用请求，实际查询仍需要程序执行对应的函数。
