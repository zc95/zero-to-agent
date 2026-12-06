"""使用 JSON Schema 请求结构化输出，再用 Pydantic 验证模型回复。"""

# 运行前的依赖和密钥配置见 06-tool-calling/config/README.md。
# 在仓库根目录运行：.venv/bin/python '06-tool-calling/03-模型结构化输出.py'
# 本例发送一次模型请求，按实际用量计费。

# BaseModel：定义并校验数据结构；ConfigDict：配置 Pydantic 模型行为；ValidationError：表示数据验证失败的错误。
from pydantic import BaseModel, ConfigDict, ValidationError

# 从当前章节的配置目录导入模型客户端和模型名。
# client：已配置的模型 API 客户端，用于发送请求；model：当前练习使用的模型名称。
from config.deepseek import client, model


# Task 定义任务字段，和上一节一样由 Pydantic 验证。
class Task(BaseModel):
    # 禁止出现模型未定义的额外字段。
    model_config = ConfigDict(extra="forbid")

    # 标题必须是字符串。
    title: str
    # 完成状态必须是布尔值。
    done: bool


# model_json_schema() 把字段规则转换成 JSON Schema，供 API 使用。
schema = Task.model_json_schema()

with client:
    response = client.responses.create(
        model=model,
        input="从这句话提取任务：学习 Python 还没有完成。",
        # text.format 是 DeepSeek Responses API 定义的输出格式参数。
        # json_schema 模式要求输出遵循传入的 schema；name 是给这份格式起的名称。
        text={"format": {"type": "json_schema", "name": "task", "schema": schema}},
    )

print("模型返回的 JSON：", response.output_text)

try:
    # 再用相同的 Task 模型验证返回文本，strict=True 开启严格类型校验。
    task = Task.model_validate_json(response.output_text, strict=True)
    print("任务标题：", task.title)
    print("是否完成：", task.done)
# as error 将捕获的错误保存起来，以便显示具体验证问题。
except ValidationError as error:
    # 输出为空、JSON 格式错误或数据不符合规则时，显示验证错误。
    print("模型输出验证失败：", error)

# 练习结论：本次模型按 Task 的 Schema 返回了 title 和 done，Pydantic 验证通过。
# 验证字段格式和类型后，仍需要根据原文检查提取内容是否正确。
