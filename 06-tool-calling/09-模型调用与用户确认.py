"""让模型提出删除工具调用，由用户确认后决定是否执行。"""

# 运行前的依赖和密钥配置见 06-tool-calling/config/README.md。
# 在仓库根目录运行：.venv/bin/python '06-tool-calling/09-模型调用与用户确认.py'
# 本例发送一次模型请求，按实际用量计费；删除的只是内存中的模拟数据。
# 流程：模型提出工具调用 → 程序检查参数并询问用户 → 执行或取消 → 程序显示实际结果。

# BaseModel：定义数据结构；ConfigDict：配置验证规则；ValidationError：表示验证失败的错误。
from pydantic import BaseModel, ConfigDict, ValidationError

# client：模型 API 客户端；model：当前使用的模型名称。
from config.deepseek import client, model

# 模拟任务数据，每次重新运行都会恢复，不会修改真实数据库。
tasks = {7: "学习 Python"}


# 定义删除工具的参数规则。
class DeleteArguments(BaseModel):
    # 禁止模型传入没有声明的额外字段。
    model_config = ConfigDict(extra="forbid")
    # task_id 必须是整数，表示要删除的任务编号。
    task_id: int


# 真正修改模拟数据的函数；只有用户确认后才调用它。
def delete_task(task_id: int) -> dict:
    # pop() 删除指定编号，并返回对应的任务标题。
    title = tasks.pop(task_id)
    return {"status": "deleted", "task_id": task_id, "title": title}


# 告诉模型可以提出什么工具调用，不会自动执行下面的函数。
tools = [
    {
        # 表示函数工具。
        "type": "function",
        # 工具名称由程序与本地函数对应起来。
        "name": "delete_task",
        # 说明工具用途，帮助模型选择。
        "description": "根据任务编号删除任务。",
        # 根据 Pydantic 模型生成参数的 JSON Schema。
        "parameters": DeleteArguments.model_json_schema(),
    }
]

# 用户提出删除请求；这还不是执行删除的确认。
messages = [{"role": "user", "content": "请删除编号为 7 的任务，用纯文本回答。"}]

with client:
    # 第一次请求让模型选择是否提出工具调用。
    response = client.responses.create(
        model=model, input=messages, tools=tools, reasoning={"effort": "none"}
    )

    tool_called = False
    for item in response.output:
        # function_call 表示模型提出的函数工具调用；其他类型在此跳过。
        if item.type != "function_call":
            continue

        tool_called = True
        print("模型请求工具：", item.name, item.arguments)

        # 名称不匹配时不执行函数。
        if item.name != "delete_task":
            result = {"error": "未知工具，未执行操作"}
        else:
            try:
                # 严格校验模型返回的 JSON 参数。
                args = DeleteArguments.model_validate_json(item.arguments, strict=True)
                if args.task_id not in tasks:
                    result = {"error": "任务不存在，未执行删除"}
                else:
                    # 在用户确认前展示具体操作和任务标题。
                    print(f"准备删除：编号 {args.task_id}，任务「{tasks[args.task_id]}」。")
                    # input() 从终端读取用户输入；strip() 去掉两端空白。
                    answer = input("确认删除吗？输入 y 确认，输入其他内容取消：").strip()
                    if answer == "y":
                        # 只有用户明确同意，才执行本地删除函数。
                        result = delete_task(args.task_id)
                    else:
                        # 用户取消时，直接返回取消结果，不调用删除函数。
                        result = {"status": "cancelled", "task_id": args.task_id}
            except ValidationError:
                # 参数不合法时，不询问确认，也不执行删除。
                result = {"error": "工具参数不合法，未执行删除"}

        print("程序执行结果：", result)
        # 根据程序实际结果直接显示，避免模型把取消误说成删除成功。
        if result.get("status") == "deleted":
            print(f"操作结果：已删除编号为 {result['task_id']} 的任务。")
        elif result.get("status") == "cancelled":
            print(f"操作结果：已取消删除，编号为 {result['task_id']} 的任务仍保留。")
        else:
            # 未知工具、参数不合法或任务不存在时，展示对应错误。
            print("操作结果：", result["error"])

    if not tool_called:
        # 模型没有提出工具调用时，不执行删除。
        print("模型没有请求工具：", response.output_text)

print("当前任务：", tasks)

# 练习结论：用户取消时任务保留，关键操作结果由程序直接根据执行状态显示。
