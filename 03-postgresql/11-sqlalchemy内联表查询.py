"""用 INNER JOIN 读取已经分类的任务及分类名称。"""

# 在仓库根目录的终端运行。先完成 SQL 07，准备分类表和任务的 category_id 列。
# .venv/bin/python "03-postgresql/11-sqlalchemy内联表查询.py"

# Text：表示数据库中的文本列类型；create_engine：创建数据库连接引擎；select：构造数据库查询语句。
from sqlalchemy import Text, create_engine, select
# DeclarativeBase：为 SQLAlchemy 的 ORM 模型提供基类；Mapped：标注 ORM 属性对应的数据类型；Session：管理数据库查询、写入和事务；mapped_column：配置 ORM 属性对应的数据库列。
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column


# 沿用 05 的 ORM 基类。这里保留本节用到的模型，让脚本能独立运行。
class Base(DeclarativeBase):
    pass


class TaskCategory(Base):
    __tablename__ = "task_categories"
    __table_args__ = {"schema": "public"}

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(Text)


# 这个模型对应已有的 public.tasks，只声明本节要用的列和主键。
class Task(Base):
    __tablename__ = "tasks"
    __table_args__ = {"schema": "public"}

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(Text)
    # 分类编号可以是整数，也可以是 None，表示任务还没分配分类。
    category_id: Mapped[int | None]


engine = create_engine("postgresql+psycopg://localhost:5432/agent_learning")


# 对应 SQL。ON 后面写两张表如何配对。
# SELECT t.id, t.title, c.name AS category_name
# FROM public.tasks AS t
# INNER JOIN public.task_categories AS c ON t.category_id = c.id
# ORDER BY t.id;

# select() 指定要输出的三列。label() 给分类名称这一列起别名，对应 SQL 的 AS。
# select_from(Task) 对应 FROM，明确从任务表开始。
# join(右表, 匹配条件) 默认是 INNER JOIN。这里用 == 构造 SQL 的等号条件。
statement = (
    select(Task.id, Task.title, TaskCategory.name.label("category_name"))
    .select_from(Task)
    .join(TaskCategory, Task.category_id == TaskCategory.id)
    .order_by(Task.id)
)

with Session(engine) as session:
    # execute() 返回一行里的全部三列。scalars() 只取每行的第一项，这里需要全部列。
    rows = session.execute(statement).all()
    # 每一行有三列。for 后面的三个名字按 select() 的列顺序接收它们。
    for task_id, task_title, category_name in rows:
        print(task_id, task_title, category_name)
    # 空列表在 if 判断里相当于 False。not 取反，所以这里表示「一行都没查到」。
    if not rows:
        print("当前没有匹配到分类的任务。")

# 如果沿用 SQL 07 的示例数据，任务 1 和 3 都会显示「SQL 基础」。
# 未分类任务的 category_id 是 NULL，匹配不到分类，这里不会显示。
