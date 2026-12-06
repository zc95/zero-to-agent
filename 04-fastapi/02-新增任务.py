"""用 POST /tasks 把新任务保存到 PostgreSQL。"""

# 如果第 01 节还在运行，先在原终端按 Control + C。
# 在仓库根目录启动。使用本机 agent_learning 数据库里已有的 public.tasks 表。
# .venv/bin/fastapi dev "04-fastapi/02-新增任务.py"
# 打开 http://127.0.0.1:8000/docs，执行 POST /tasks。
# 请求体可填 {"title": "练习保存到数据库"}。预期返回 201 和数据库生成的 id。
# 执行 GET /tasks，或在 DBeaver 用下面的 SQL 查询。重启服务后，这条任务仍然存在。
# SELECT id, title, done FROM public.tasks WHERE title = '练习保存到数据库' ORDER BY id;
# 每次成功提交 POST 都会新增一条记录。

# Annotated：在类型标注中附加参数校验或说明信息。
from typing import Annotated

# Body：声明和说明 HTTP 请求体参数；FastAPI：创建 Web 应用并注册接口；status：提供 HTTP 状态码常量。
from fastapi import Body, FastAPI, status
# BaseModel：定义并校验数据结构；ConfigDict：配置 Pydantic 模型行为；Field：设置字段的校验规则、说明和示例。
from pydantic import BaseModel, ConfigDict, Field
# Text：表示数据库中的文本列类型；create_engine：创建数据库连接引擎；select：构造数据库查询语句。
from sqlalchemy import Text, create_engine, select
# DeclarativeBase：为 SQLAlchemy 的 ORM 模型提供基类；Mapped：标注 ORM 属性对应的数据类型；Session：管理数据库查询、写入和事务；mapped_column：配置 ORM 属性对应的数据库列。
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column


# 沿用 SQLAlchemy 练习的模型基类。本节直接映射已有的任务表。
class Base(DeclarativeBase):
    pass


class Task(Base):
    # 指定表名为 tasks。
    __tablename__ = "tasks"
    # 指定表所在的模式为 public，合起来对应 public.tasks。
    __table_args__ = {"schema": "public"}

    # Mapped 标注属性对应的类型；primary_key=True 指定 id 为主键。
    id: Mapped[int] = mapped_column(primary_key=True)
    # title 是字符串，对应数据库的 TEXT 列。
    title: Mapped[str] = mapped_column(Text)
    # True 表示已完成，False 表示待办。
    done: Mapped[bool]


# TaskCreate 描述客户端发来的 JSON。FastAPI 会先校验它，再调用新增函数。
class TaskCreate(BaseModel):
    # 先去掉首尾空白，再检查长度。只有空格的标题也会被拒绝。
    model_config = ConfigDict(str_strip_whitespace=True)

    # title 是必填字符串。Field() 给出长度限制、Swagger 说明和示例。
    title: str = Field(
        min_length=1,
        max_length=120,
        description="任务标题。去掉首尾空白后须为 1 到 120 个字符。",
        examples=["练习保存到数据库"],
    )


# TaskResponse 定义接口向前端返回哪些字段。Field() 的说明和示例会出现在文档中。
class TaskResponse(BaseModel):
    # from_attributes=True 让 Pydantic 可以从 task.id、task.title 等对象属性取值。
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="数据库中的任务编号。", examples=[1])
    title: str = Field(description="任务标题。", examples=["练习建表"])
    done: bool = Field(description="任务是否已完成。", examples=[False])


# 应用共用一个 engine，由它管理到 PostgreSQL 的连接。实际查询时才会打开连接。
engine = create_engine("postgresql+psycopg://localhost:5432/agent_learning")
app = FastAPI(title="任务接口练习", description="在 PostgreSQL 中新增和查询任务。")


@app.get(
    "/tasks",
    tags=["任务"],
    summary="查询任务列表",
    description="读取练习库中的任务，按编号从小到大返回。",
    response_model=list[TaskResponse],
    response_description="任务列表。任务表为空时返回空数组。",
)
def list_tasks() -> list[TaskResponse]:
    # 这里用普通 def，因为本节的 SQLAlchemy Session 使用同步数据库驱动。
    # 每次收到 GET 请求都创建一个 Session，查询结束后离开 with 时自动关闭。
    with Session(engine) as session:
        # select(Task) 准备查询任务，order_by(Task.id) 对应 SQL 的 ORDER BY id。
        statement = select(Task).order_by(Task.id)
        # scalars() 执行查询并取出每行的 Task 对象，all() 把对象收成列表。
        tasks = session.scalars(statement).all()
        # 在会话关闭前，把 ORM 对象转成响应模型。FastAPI 会把这些模型转成 JSON。
        # 方括号里的 for 会处理每条任务，表里没数据时就得到 []。
        return [TaskResponse.model_validate(task) for task in tasks]


@app.post(
    "/tasks",
    tags=["任务"],
    summary="新增任务",
    description="将新任务保存到练习库。由 PostgreSQL 生成编号，完成状态初始为待办。",
    status_code=status.HTTP_201_CREATED,
    response_model=TaskResponse,
    response_description="已保存的任务，含数据库生成的任务编号。",
)
def create_task(
    # Annotated 给 TaskCreate 附加请求体说明。payload 是校验后的 Pydantic 对象。
    payload: Annotated[TaskCreate, Body(description="新增任务的 JSON 请求体。")],
) -> TaskResponse:
    # 这里和 GET 一样，每次请求用自己的 Session，离开 with 时会关闭。
    with Session(engine) as session:
        # Task 是对应数据库表的 ORM 对象。id 留给 PostgreSQL 生成。
        task = Task(title=payload.title, done=False)
        # add() 先向 Session 登记新任务。commit() 执行待处理的 INSERT，并提交事务。
        session.add(task)
        session.commit()

        # refresh() 从数据库重新读取这条任务，让对象带上数据库里的值，包括生成的 id。
        session.refresh(task)
        # Pydantic 从 ORM 对象读取 id、title、done，FastAPI 再把响应模型转成 JSON。
        return TaskResponse.model_validate(task)
