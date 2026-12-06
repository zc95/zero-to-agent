"""用 SQLAlchemy 2.0 查询未完成的任务，并按编号排序。"""

# 在仓库根目录的终端运行。脚本只查询已有的任务。
# .venv/bin/python "03-postgresql/06-sqlalchemy查询待办列表.py"

# Text：表示数据库中的文本列类型；create_engine：创建数据库连接引擎；select：构造数据库查询语句。
from sqlalchemy import Text, create_engine, select
# DeclarativeBase：为 SQLAlchemy 的 ORM 模型提供基类；Mapped：标注 ORM 属性对应的数据类型；Session：管理数据库查询、写入和事务；mapped_column：配置 ORM 属性对应的数据库列。
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column


# 沿用 05 的 ORM 模型定义，保持练习可以独立运行。
class Base(DeclarativeBase):
    pass


class Task(Base):
    __tablename__ = "tasks"
    __table_args__ = {"schema": "public"}

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(Text)
    done: Mapped[bool]


engine = create_engine("postgresql+psycopg://localhost:5432/agent_learning")

with Session(engine) as session:
    # statement 是「查询语句」。链上的方法依次补上筛选和排序条件。
    # 1. select(Task) 准备查询任务对象。此时只是在组装查询语句。
    # where(...) 指定筛选条件。is_(False) 生成 SQL 的 IS FALSE，只找未完成的任务。
    # order_by(Task.id) 按编号从小到大排序，和 SQL 的 ORDER BY id 一样。
    statement = select(Task).where(Task.done.is_(False)).order_by(Task.id)

    # 2. scalars(statement) 执行查询，并从每行结果取出 Task 对象。
    # all() 把这些对象收成一个列表。没有符合条件的任务时，会得到空列表 []。
    tasks = session.scalars(statement).all()

    # 3. len(tasks) 统计任务数。for 逐个取出列表里的任务对象，再读它的编号和标题。
    print("待办任务数", len(tasks))
    for task in tasks:
        print(task.id, task.title)
