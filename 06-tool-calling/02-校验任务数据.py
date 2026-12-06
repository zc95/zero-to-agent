"""使用 Pydantic 验证 JSON 中的任务字段和类型。"""

# 首次使用时，在仓库根目录安装依赖。
# .venv/bin/python -m pip install pydantic
# 在仓库根目录运行：.venv/bin/python '06-tool-calling/02-校验任务数据.py'
# 本例使用预先准备的示例，不会调用模型 API。

# BaseModel：定义并校验数据结构；ValidationError：表示数据验证失败的错误。
from pydantic import BaseModel, ValidationError


# 继承 BaseModel，定义任务应该包含的字段和字段类型。
class Task(BaseModel):
    # 任务标题应为字符串。
    title: str
    # 完成状态应为布尔值。
    done: bool


# 两条都是格式正确的 JSON，但第二条把 done 写成了字符串。
examples = [
    '{"title": "学习 Python", "done": false}',
    '{"title": "学习 Python", "done": "未完成"}',
]

# 依次取出每条示例；try 中的验证报错时，由下方 except 处理。
for text in examples:
    try:
        # model_validate_json() 先解析 JSON，再按 Task 的字段和类型验证。
        # strict=True 对本例的字段使用严格类型，避免将字符串自动转换为布尔值。
        task = Task.model_validate_json(text, strict=True)
        print("验证成功：", task)
        print("任务标题：", task.title)
        print("完成状态：", task.done)
    # as error 把捕获到的错误保存到变量 error，方便打印具体原因。
    except ValidationError as error:
        # JSON 格式不对、字段缺失或类型不符合时，显示验证错误。
        print("验证失败：", error)

# 练习结论：JSON 格式正确不代表字段类型正确；严格校验可以发现本例的字符串类型错误。
