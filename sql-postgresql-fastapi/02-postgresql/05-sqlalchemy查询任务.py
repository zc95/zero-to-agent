"""用 SQLAlchemy 2.0 的 ORM 按主键查询已有任务。"""

# 为什么学 ORM
# 上一节用 Psycopg 手写 SELECT，查到的是一行数据。用了 ORM，可以把这一行读成 Task 对象，
# 用 task.title 取标题，也可以改变对象属性，再让 SQLAlchemy 生成对应的 SQL。
# 多个接口可以共用这份 Task 映射。下面先用 ORM 完成你熟悉的操作：查 10 号任务。

# 下面的命令都在仓库根目录的终端运行。python/.venv/bin/python 是项目虚拟环境的 Python。
# -m pip 表示用这个 Python 运行 pip。版本范围锁定在 2.0 系列，已经安装就可以直接运行脚本。
# python/.venv/bin/python -m pip install 'SQLAlchemy>=2.0,<2.1'
# python/.venv/bin/python "sql-postgresql-fastapi/02-postgresql/05-sqlalchemy查询任务.py"

# from ... import ... 从指定模块导入后面列出的名字。
# Text 代表数据库的 TEXT 类型。create_engine() 用来创建管理数据库连接的引擎。
from sqlalchemy import Text, create_engine

# sqlalchemy.orm 是 SQLAlchemy 专门放 ORM 功能的子模块。
# DeclarativeBase 是库提供的基类，用于定义我们自己的 ORM 模型基类。
# Mapped[...] 标注会映射为数据库列的属性。mapped_column() 可以补充列类型、主键等设置。
# Session 表示一次数据库操作的会话，通过它查询记录或保存改动。
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column


# class 子类(父类) 表示继承。Base 继承 DeclarativeBase，成为本项目 ORM 模型共同的父类。
# 将来映射别的表时，也可以让新模型继承同一个 Base。
class Base(DeclarativeBase):
    # pass 表示这里暂时不用给 Base 增加属性或方法，父类提供的能力仍可用。
    pass


# Task 代表任务。它继承 Base，所以 SQLAlchemy 可以根据类里的设置将它映射到表。
class Task(Base):
    # __tablename__ 是 SQLAlchemy 约定的表名属性。
    # __table_args__ 是表的附加设置。这里用字典指定 schema，两行合起来指向已有的 public.tasks。
    __tablename__ = "tasks"
    __table_args__ = {"schema": "public"}

    # 这里只映射本节用得到的列。定义模型时，SQLAlchemy 会登记映射，查询时再访问表。
    # 冒号后面是类型标注。Mapped[int] 表示 id 对应一列，Python 读取到的值是整数。
    # 等号右边的 mapped_column(primary_key=True) 告诉 ORM，id 是这张表的主键。
    id: Mapped[int] = mapped_column(primary_key=True)
    # str 表示 Python 字符串。Text 指明现有数据库列的类型是 TEXT。
    title: Mapped[str] = mapped_column(Text)
    # bool 表示 True 或 False。SQLAlchemy 可以从标注推断这一列是 BOOLEAN。
    done: Mapped[bool]


# 连接地址由数据库类型、驱动、主机、端口和库名组成。
# postgresql+psycopg 表示用 Psycopg 连 PostgreSQL。localhost:5432 是本机的主机和端口。
# agent_learning 是数据库名。create_engine() 建立引擎，等需要查询时才打开数据库连接。
engine = create_engine("postgresql+psycopg://localhost:5432/agent_learning")

# Session(engine) 创建会话，使用 engine 提供的连接。as session 给会话对象取名。
# with 管理会话的使用范围，离开缩进块时会自动关闭会话。
with Session(engine) as session:
    # get(模型类, 主键值) 根据模型找到表，然后按主键查询。
    # Task 是模型类，10 是要找的编号。查到时返回一个 Task 对象，查不到时返回 None。
    task = session.get(Task, 10)
    # is None 检查结果是否为空。符合条件时执行 if 块，否则执行 else 块。
    if task is None:
        print("找不到编号为 10 的任务。")
    else:
        # task 是查到的对象，用点号读取 id、title、done 三个属性。
        print("任务编号", task.id)
        print("任务标题", task.title)
        print("已完成", task.done)
