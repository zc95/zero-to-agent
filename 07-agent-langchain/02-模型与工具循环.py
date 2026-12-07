"""让模型根据工具结果决定是否继续查询。"""

# 运行前的依赖和密钥配置见 07-agent-langchain/config/README.md。
# 在仓库根目录运行：.venv/bin/python '07-agent-langchain/02-模型与工具循环.py'
# 本例调用模型 API，按实际用量计费；任务数据保存在本地，不连接数据库。
# 流程：请求模型 → 执行工具 → 回传结果 → 再次请求模型，直到回答或达到次数上限。

# json：将工具结果转换为 JSON 字符串。
import json

# BaseModel：定义数据结构；ConfigDict：配置验证规则；ValidationError：表示验证失败的错误。
from pydantic import BaseModel, ConfigDict, ValidationError

# client：模型 API 客户端；model：当前使用的模型名称。
from config.deepseek import client, model

# 模拟数据：任务 7 未完成，因此模型可能还需要查询任务 8。
tasks = {
    7: {"title": "学习 Python", "done": False},
    8: {"title": "学习模型 API", "done": True},
}


# 定义查询工具所需的参数。
class TaskArguments(BaseModel):
    # 禁止出现未声明的额外字段。
    model_config = ConfigDict(extra="forbid")
    # 任务编号必须是整数。
    task_id: int


# 程序执行这个函数，模型不能直接读取 tasks。
def get_task_status(task_id: int) -> dict:
    task = tasks.get(task_id)
    if task is None:
        return {"error": "未找到该任务"}
    return {"task_id": task_id, "title": task["title"], "done": task["done"]}


# 工具说明发给模型，帮助模型选择调用方式。
tools = [
    {
        # function 表示函数工具。
        "type": "function",
        # 模型返回的名称，由程序匹配到对应函数。
        "name": "get_task_status",
        # 告诉模型工具的用途。
        "description": "根据任务编号查询任务标题和完成状态。",
        # 从 Pydantic 模型生成参数规则。
        "parameters": TaskArguments.model_json_schema(),
    }
]

# 用户的问题需要先看任务 7 的状态，才能决定是否查询任务 8。
messages = [{"role": "user", "content": "查询任务 7；如果它未完成，再查询任务 8。请用纯文本回答。"}]

# 限制模型请求的次数，防止程序一直循环及产生过多费用。
max_rounds = 4

with client:
    # range(1, max_rounds + 1) 依次产生 1 到 4，作为本次请求的轮数。
    for round_number in range(1, max_rounds + 1):
        print(f"\n第 {round_number} 次请求模型")
        response = client.responses.create(
            model=model, input=messages, tools=tools, reasoning={"effort": "none"}
        )

        # 保存模型本轮的所有输出，后续请求需要带上这些内容。
        for item in response.output:
            # model_dump() 将输出对象转为字典；exclude_none=True 省略空值。
            messages.append(item.model_dump(exclude_none=True))

        # 用列表收集本轮的工具调用，模型也可能一次提出多个调用。
        tool_calls = [item for item in response.output if item.type == "function_call"]
        if not tool_calls:
            # 没有工具调用时，打印模型回答并结束循环。
            print("模型回答：", response.output_text or "模型没有返回文本。")
            break

        for item in tool_calls:
            print("模型请求工具：", item.name, item.arguments)
            if item.name != "get_task_status":
                result = {"error": "未知工具"}
            else:
                try:
                    # 先严格验证 JSON 参数，再由程序执行工具函数。
                    args = TaskArguments.model_validate_json(item.arguments, strict=True)
                    result = get_task_status(args.task_id)
                except ValidationError:
                    result = {"error": "工具参数不符合要求"}

            print("工具结果：", result)
            # 工具结果追加到历史，下一轮会一起发送给模型。
            messages.append(
                {
                    # API 约定：表示这条内容是函数工具的执行结果。
                    "type": "function_call_output",
                    # 让 API 知道这个结果属于哪一次工具调用。
                    "call_id": item.call_id,
                    # dumps() 类似 JSON.stringify()；ensure_ascii=False 保留中文。
                    "output": json.dumps(result, ensure_ascii=False),
                }
            )
    else:
        # for 正常执行完而没有遇到 break 时，执行这里。
        # 也就是说，达到请求次数上限后仍未收到最终回答。
        print("已达到模型请求次数上限，停止执行。")

# 练习结论：任务 7 未完成时，模型继续查询任务 8，再根据两次结果回答。
# 每次工具都由程序执行；模型是否继续调用，取决于其本轮返回的内容。
