"""用 SQLAlchemy 2.0 的 ORM 新增任务，并打印数据库生成的编号。"""

# 沿用第 05 节装好的 SQLAlchemy 和 Psycopg。在仓库根目录的终端运行下面的命令。
# .venv/bin/python "03-postgresql/07-sqlalchemy新增任务.py"
# 每运行一次都会插入一行。先运行一次，再到 DBeaver 刷新 public.tasks。

# Text：表示数据库中的文本列类型；create_engine：创建数据库连接引擎。
from sqlalchemy import Text, create_engine
# DeclarativeBase：为 SQLAlchemy 的 ORM 模型提供基类；Mapped：标注 ORM 属性对应的数据类型；Session：管理数据库查询、写入和事务；mapped_column：配置 ORM 属性对应的数据库列。
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column


# Base 是 ORM 模型的基类。这里沿用第 05 节的定义，让本文件可以独立运行。
class Base(DeclarativeBase):
    pass


class Task(Base):
    # __tablename__ 指定表名。
    __tablename__ = "tasks"
    # schema 指定模式；表名和模式合起来对应 public.tasks。
    __table_args__ = {"schema": "public"}

    # Mapped 描述属性类型；primary_key=True 指定 id 为主键。
    id: Mapped[int] = mapped_column(primary_key=True)
    # title 是字符串，对应数据库的 TEXT 列。
    title: Mapped[str] = mapped_column(Text)
    # done 是布尔值，表示任务是否完成。
    done: Mapped[bool]


# create_engine() 配置连接。用 Psycopg 驱动连接本机 5432 端口上的 agent_learning。
engine = create_engine("postgresql+psycopg://localhost:5432/agent_learning")

# Session 是这一次数据库操作用的会话，as session 给它取名，离开 with 时会关闭会话。
with Session(engine) as session:
    # 1. 创建一个 Python 对象。title= 和 done= 给对象的同名属性传值。
    # False 表示未完成。id 留给数据库在插入时自动生成。此时任务只在 Python 里。
    task = Task(title="用 SQLAlchemy 新增任务", done=False)

    # 2. add() 表示「把这个对象交给会话，准备保存」。这一步先登记待写入的任务。
    session.add(task)

    # 3. commit() 表示「提交」。SQLAlchemy 先发出待执行的 INSERT，再提交数据库事务。
    # commit() 返回后，DBeaver 用另一条连接也能查到这条记录。
    session.commit()

    # 4. 预期打印新编号、任务标题和 False，False 表示任务刚新增，还没完成。
    # 用点号读取对象属性。提交后第一次读取属性时，会话会重新查询这条记录。
    # task.id 是数据库生成的编号，以终端的实际输出为准。
    print("新增任务编号", task.id)
    print("任务标题", task.title)
    print("已完成", task.done)
