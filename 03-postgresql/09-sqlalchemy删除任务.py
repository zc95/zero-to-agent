"""用 ORM 删除一条专门为本次练习创建的任务。"""

# 在仓库根目录的终端运行。练习只删除本次生成的任务编号。
# .venv/bin/python "03-postgresql/09-sqlalchemy删除任务.py"

# Text：表示数据库中的文本列类型；create_engine：创建数据库连接引擎。
from sqlalchemy import Text, create_engine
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
    title: Mapped[str] = mapped_column(Text)
    done: Mapped[bool]


engine = create_engine("postgresql+psycopg://localhost:5432/agent_learning")

with Session(engine) as session:
    # 先准备一条演示记录。flush() 把 INSERT 发给数据库，并取回生成的编号。
    # 此时仍在同一笔事务里。本脚本最后才提交，演示记录不会作为待办留在表里。
    task = Task(title="SQLAlchemy 删除练习", done=False)
    # add() 先登记新增，flush() 这时才发出 INSERT。数据库生成的 id 可以通过 task.id 读取。
    session.add(task)
    session.flush()
    task_id = task.id
    print("本次将删除的任务", task_id, task.title)

    # delete(task) 把这个任务标记为待删除。提交时 ORM 会根据主键执行 DELETE。
    # delete() 接收 Task 对象。如果要删除已有任务，可以先用 session.get() 查询。
    session.delete(task)
    # commit() 先执行待删除操作，再提交整笔事务。测试任务在这笔事务里先插入、后删除。
    session.commit()

# 换一个会话按编号查询，验证提交后的结果。预期打印 None。
with Session(engine) as session:
    print("删除后查询结果", session.get(Task, task_id))
