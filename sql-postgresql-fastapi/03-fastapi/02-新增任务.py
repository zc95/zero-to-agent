"""用 POST 新增任务，并在 GET 中查看新增结果。"""

# 在仓库根目录运行。若第 01 节的服务仍在运行，先在它的终端按 Control + C。
# python/.venv/bin/fastapi dev "sql-postgresql-fastapi/03-fastapi/02-新增任务.py"
# 打开 http://127.0.0.1:8000/docs，展开「任务」分组里的 POST /tasks。
# 点 Try it out，在请求体里填写 {"title": "练习新增接口"}，然后点 Execute。
# 预期收到 201 和新任务。再执行 GET /tasks，列表里会多出一条任务。
# 把请求体换成 {} 或 {"title": "   "}，会看到 422 校验错误。
# 任务只存在当前进程的内存里，重启服务后会回到两条初始任务。

from typing import Annotated

from fastapi import Body, FastAPI, status
from pydantic import BaseModel, ConfigDict, Field


# BaseModel 是 Pydantic 的基类。继承它之后，可以用类型标注声明和校验字段。
# TaskCreate 描述客户端提交的 JSON，可以类比 NestJS 的新增任务 DTO。
class TaskCreate(BaseModel):
    # 先去掉字符串首尾的空白，再做长度校验，所以全是空格的标题也会被拒绝。
    model_config = ConfigDict(str_strip_whitespace=True)

    # str 声明标题是字符串。Field() 设置长度限制、文档说明和示例。
    # 这里没有给默认值，所以客户端必须提供 title。
    title: str = Field(
        min_length=1,
        max_length=120,
        description="任务标题。去掉首尾空白后须为 1 到 120 个字符。",
        examples=["练习新增接口"],
    )


# 响应模型描述接口实际返回的字段。id 和 done 由服务端填写。
class TaskResponse(BaseModel):
    id: int = Field(description="任务编号。", examples=[3])
    title: str = Field(description="任务标题。", examples=["练习新增接口"])
    done: bool = Field(description="任务是否已完成。", examples=[False])


# title 和 description 显示在 Swagger 文档顶部。
app = FastAPI(title="任务接口练习", description="练习新增任务与查询任务列表。")

# list[TaskResponse] 表示列表里的每一项都是 TaskResponse 对象。
tasks: list[TaskResponse] = [
    TaskResponse(id=1, title="练习建表", done=True),
    TaskResponse(id=2, title="学习 FastAPI", done=False),
]


# tags 是 Swagger 中的分组名。summary 是展开前显示的接口标题。
# response_model 描述返回的数据结构，response_description 描述成功响应。
@app.get(
    "/tasks",
    tags=["任务"],
    summary="查询任务列表",
    description="返回当前内存中的所有任务，按新增顺序排列。",
    response_model=list[TaskResponse],
    response_description="任务列表。",
)
async def list_tasks() -> list[TaskResponse]:
    # async def 定义异步函数。本节只访问内存，所以函数体里没有要 await 的操作。
    return tasks


# POST 和 GET 可以共用 /tasks，HTTP 方法会区分它们。
# HTTP_201_CREATED 对应状态码 201，表示已经创建了一条任务。
@app.post(
    "/tasks",
    tags=["任务"],
    summary="新增任务",
    description="根据标题创建一条待办任务，由服务端分配编号。",
    status_code=status.HTTP_201_CREATED,
    response_model=TaskResponse,
    response_description="新创建的任务。",
)
async def create_task(
    # Annotated 给原来的 TaskCreate 类型补充信息。Body() 把说明写进接口文档。
    # FastAPI 会先按 TaskCreate 校验 JSON，校验成功后才调用这个函数。
    payload: Annotated[TaskCreate, Body(description="新增任务的 JSON 请求体。")],
) -> TaskResponse:
    # payload 是校验后的请求体对象。用 payload.title 读取客户端传入的标题。
    # 本节只有新增操作，可以用当前条数加 1 生成编号。接数据库后会用数据库生成的编号。
    task = TaskResponse(id=len(tasks) + 1, title=payload.title, done=False)
    tasks.append(task)  # append() 把新任务放到列表末尾，下次 GET 就能查到。
    return task
