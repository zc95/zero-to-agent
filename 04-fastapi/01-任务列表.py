"""通过 SQLAlchemy 查询 PostgreSQL，并用 GET /tasks 返回任务列表。"""

# 首次使用时在仓库根目录安装依赖。[standard] 包含启动服务所需的 fastapi 命令。
# .venv/bin/python -m pip install 'fastapi[standard]'
# 在仓库根目录运行。请确认本机 PostgreSQL 已启动，agent_learning 里已有 public.tasks 表。
# .venv/bin/fastapi dev "04-fastapi/01-任务列表.py"
# 打开 http://127.0.0.1:8000/docs，在「任务」分组中执行 GET /tasks。
# 预期返回 200。记录来自数据库，可以在 DBeaver 里用下面的 SQL 对照。
# SELECT id, title, done FROM public.tasks ORDER BY id;

# FastAPI：创建 Web 应用并注册接口。
from fastapi import FastAPI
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


# TaskResponse 定义接口向前端返回哪些字段。Field() 的说明和示例会出现在文档中。
class TaskResponse(BaseModel):
    # from_attributes=True 让 Pydantic 可以从 task.id、task.title 等对象属性取值。
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="数据库中的任务编号。", examples=[1])
    title: str = Field(description="任务标题。", examples=["练习建表"])
    done: bool = Field(description="任务是否已完成。", examples=[False])


# 应用共用一个 engine，由它管理到 PostgreSQL 的连接。实际查询时才会打开连接。
engine = create_engine("postgresql+psycopg://localhost:5432/agent_learning")
app = FastAPI(title="任务接口练习", description="从 PostgreSQL 读取任务列表。")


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
