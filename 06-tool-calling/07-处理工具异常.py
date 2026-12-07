"""捕获工具执行时的连接异常，并把失败信息返回模型。"""

# 运行前的依赖和密钥配置见 06-tool-calling/config/README.md。
# 在仓库根目录运行：.venv/bin/python '06-tool-calling/07-处理工具异常.py'
# 本例最多发送两次模型请求，按实际用量计费。
#
# 整体流程：
# 1. 程序把用户问题和可用工具的说明发给模型。
# 2. 模型提出工具名和参数；程序验证参数，执行对应的 Python 函数。
# 3. 工具执行时模拟连接异常，程序捕获异常并把失败信息返回给模型。

# json：Python 标准库，用于 JSON 与 Python 数据之间的转换。
import json

# BaseModel：定义并校验数据结构；ConfigDict：配置 Pydantic 模型行为；ValidationError：表示数据验证失败的错误。
from pydantic import BaseModel, ConfigDict, ValidationError

# client：已配置的模型 API 客户端，用于发送请求；model：当前练习使用的模型名称。
from config.deepseek import client, model

# 继承 BaseModel，定义工具参数需要符合的结构。
class TaskArguments(BaseModel):
    # extra="forbid" 表示参数中出现没有声明的字段时，验证不通过。
    model_config = ConfigDict(extra="forbid")
    # task_id 是必填字段，预期类型为整数。
    task_id: int


# 模拟查询工具：这里不连接真实数据库，而是主动制造连接异常。
# task_id: int 表示预期接收整数，-> dict 表示成功时预期返回字典。
def get_task_status(task_id: int) -> dict:
    # raise 主动抛出异常，类似 JavaScript 的 throw。
    # ConnectionError 是 Python 内置的连接错误类型；文字用于说明出错原因。
    raise ConnectionError("模拟查询服务连接失败")


# tools 是发给模型的工具说明列表，它描述工具，但不会自动执行函数。
tools = [
    {
        # type="function" 表示这是一个函数工具。
        "type": "function",
        # name 是模型提出调用时使用的工具名称。
        "name": "get_task_status",
        # description 帮助模型理解这个工具的用途。
        "description": "根据任务编号查询任务的完成状态。",
        # model_json_schema() 根据 TaskArguments 生成参数的 JSON Schema。
        "parameters": TaskArguments.model_json_schema(),
    }
]

# messages 按顺序保存发送给模型的对话内容。第一条是用户的问题。
messages = [{"role": "user", "content": "请查询编号为 7 的任务是否完成。"}]

with client:
    # 第一次请求发送用户问题和工具说明，让模型决定是否提出调用。
    # reasoning.effort="none" 关闭本次请求的思考模式，便于观察工具调用。
    response = client.responses.create(
        model=model, input=messages, tools=tools, reasoning={"effort": "none"}
    )

    # response.output 是模型返回的输出项列表，可能包含工具调用等内容。
    # 把这些输出项转成字典，追加到消息列表，以便第二次请求带上完整上下文。
    # append() 向列表末尾添加一个元素，类似 JavaScript 数组的 push()。
    for item in response.output:
        # model_dump() 是 SDK 对象的方法；exclude_none=True 省略值为 None 的字段。
        messages.append(item.model_dump(exclude_none=True))

    # 用这个变量记录模型是否提出过工具调用。
    tool_called = False
    # 再遍历输出项，找到模型提出的工具调用并逐个处理。
    for item in response.output:
        # function_call 是 API 返回的类型，表示模型请求调用一个函数工具。
        if item.type == "function_call":
            tool_called = True
            print("模型请求工具：", item.name, item.arguments)

            # item.name 是模型返回的工具名称字符串。程序自己决定调用哪个函数。
            # != 表示不等于：未知的工具名不会执行本地函数。
            if item.name != "get_task_status":
                result = {"error": "未知工具"}
            else:
                try:
                    # arguments 是 JSON 字符串，例如 '{"task_id": 7}'。
                    # 解析并严格验证字段；验证成功后 args 是 TaskArguments 对象。
                    args = TaskArguments.model_validate_json(item.arguments, strict=True)
                    # args.task_id 读取已验证的编号，再由 Python 执行本地函数。
                    result = get_task_status(args.task_id)
                except ValidationError:
                    # 参数格式或类型不符合要求时，不执行查询函数。
                    result = {"error": "工具参数不符合要求"}
                except ConnectionError as error:
                    # 捕获工具抛出的连接异常，避免程序直接中断。
                    # as error 将异常保存到变量中，方便在终端查看原因。
                    print("工具执行异常：", error)
                    # 返回简洁的错误信息，后面会交给模型。
                    result = {"error": "查询服务暂时不可用，请稍后重试"}

            print("程序查询结果：", result)

            # 将工具结果追加到 messages，供第二次请求发送给模型。
            messages.append(
                {
                    # function_call_output 表示这是一次工具调用的结果。
                    "type": "function_call_output",
                    # call_id 对应模型提出的调用，告诉 API 这个结果属于哪次调用。
                    "call_id": item.call_id,
                    # dumps() 将 Python 字典转成 JSON 字符串，类似 JSON.stringify()。
                    # ensure_ascii=False 让中文直接显示，便于阅读工具结果。
                    "output": json.dumps(result, ensure_ascii=False),
                }
            )

    if tool_called:
        # 第二次请求发送包含用户问题、模型调用请求和工具结果的 messages。
        # 不提供工具清单，模型根据返回的结果直接回答。
        final_response = client.responses.create(
            model=model,
            input=messages,
            reasoning={"effort": "none"},
        )
        print("模型最终回答：", final_response.output_text)
    else:
        # 如果模型选择直接回答，这一轮没有工具结果，也就不发第二次请求。
        print("模型没有请求工具：", response.output_text)

# 练习结论：工具抛出连接异常后，程序捕获异常并返回失败信息，模型据此回答。
