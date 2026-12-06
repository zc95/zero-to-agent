"""用 GROUP BY 分别统计待办和已完成的任务数。"""

# 在仓库根目录的终端运行。使用已有的 public.tasks 表。
# .venv/bin/python "03-postgresql/13-sqlalchemy分组统计.py"

# create_engine：创建数据库连接引擎；func：调用数据库函数，例如统计数量；select：构造数据库查询语句。
from sqlalchemy import create_engine, func, select
# DeclarativeBase：为 SQLAlchemy 的 ORM 模型提供基类；Mapped：标注 ORM 属性对应的数据类型；Session：管理数据库查询、写入和事务；mapped_column：配置 ORM 属性对应的数据库列。
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column


# 沿用 05 的 ORM 基类。这里保留本节用到的模型，让脚本能独立运行。
class Base(DeclarativeBase):
    pass


# 这个模型对应已有的 public.tasks，只声明本节要用的列和主键。
class Task(Base):
    __tablename__ = "tasks"
    __table_args__ = {"schema": "public"}

    id: Mapped[int] = mapped_column(primary_key=True)
    done: Mapped[bool]


engine = create_engine("postgresql+psycopg://localhost:5432/agent_learning")


# 对应 SQL。按 done 分组，每组输出一行。
# SELECT done, COUNT(*) AS task_count
# FROM public.tasks GROUP BY done ORDER BY done;

# func 可以用来调用 SQL 函数。func.count() 在这里生成 COUNT(*)，统计每组的行数。
# group_by(Task.done) 把完成状态相同的任务放一组。
# select_from(Task) 明确统计的是任务表，label() 给计数结果起名。
statement = (
    select(Task.done, func.count().label("task_count"))
    .select_from(Task)
    .group_by(Task.done)
    # order_by() 排的是分组后的结果。这里 False 在前、True 在后。
    .order_by(Task.done)
)

with Session(engine) as session:
    # 每行有两列，done 是完成状态，task_count 是该状态的任务数。
    for done, task_count in session.execute(statement).all():
        # 这是 Python 的条件表达式。done 为 True 时取「已完成」，为 False 时取「待办」。
        status = "已完成" if done else "待办"
        print(status, task_count)

# 如果表里两种状态都有，预期输出两行。只有一种状态时，只输出那一组。
# 分组来自表里的实际数据，空表不会产生任何分组。
