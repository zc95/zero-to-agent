"""使用 Pydantic 验证 JSON 中的任务字段和类型。"""

# 首次使用时，在仓库根目录安装依赖。
# .venv/bin/python -m pip install pydantic
# 在仓库根目录运行：.venv/bin/python '06-tool-calling/02-校验任务数据.py'
# 本例使用预先准备的示例，不会调用模型 API。

from pydantic import BaseModel, ValidationError


# 继承 BaseModel，定义任务应该包含的字段和字段类型。
class Task(BaseModel):
    title: str  # 任务标题应为字符串。
    done: bool  # 完成状态应为布尔值。


# 两条都是格式正确的 JSON，但第二条把 done 写成了字符串。
examples = [
    '{"title": "学习 Python", "done": false}',
    '{"title": "学习 Python", "done": "未完成"}',
]

for text in examples:
    try:
        # model_validate_json() 先解析 JSON，再按 Task 的字段和类型验证。
        # strict=True 对本例的字段使用严格类型，避免将字符串自动转换为布尔值。
        task = Task.model_validate_json(text, strict=True)
        print("验证成功：", task)
        print("任务标题：", task.title)
        print("完成状态：", task.done)
    except ValidationError as error:
        # JSON 格式不对、字段缺失或类型不符合时，显示验证错误。
        print("验证失败：", error)

# 练习结论：JSON 格式正确不代表字段类型正确；严格校验可以发现本例的字符串类型错误。
