"""用 LEFT JOIN 查询任务，保留还没分类的任务。"""

# 在仓库根目录的终端运行。先完成 SQL 07，准备分类表和任务的 category_id 列。
# .venv/bin/python "03-postgresql/12-sqlalchemy左联表查询.py"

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


# 对应 SQL。左表是 FROM 后面的 tasks。
# SELECT t.id, t.title, c.name AS category_name
# FROM public.tasks AS t
# LEFT JOIN public.task_categories AS c ON t.category_id = c.id
# ORDER BY t.id;

# 和 11 的内联表相比，这里把 join() 换成 outerjoin()，生成 LEFT OUTER JOIN。
# OUTER 可以理解成「也保留没有匹配上的左表记录」，ON 的匹配条件照旧。
statement = (
    select(Task.id, Task.title, TaskCategory.name.label("category_name"))
    .select_from(Task)
    # 第一个参数是右表，第二个参数是 ON 匹配条件。左表来自上面的 select_from(Task)。
    .outerjoin(TaskCategory, Task.category_id == TaskCategory.id)
    .order_by(Task.id)
)

with Session(engine) as session:
    # execute() 保留三列。任务没有分类时，分类名称在 SQL 里是 NULL，读到 Python 是 None。
    rows = session.execute(statement).all()
    # 三个变量按 select() 的列顺序接收任务编号、标题和分类名称。
    for task_id, task_title, category_name in rows:
        print(task_id, task_title, category_name)
    if not rows:
        print("当前任务表没有记录。")

# 有多少条任务就会输出多少行，因为每条任务最多匹配一个分类。
# 找一条分类名是 None 的任务，对照 11 的结果，看看它是否出现在内联表里。
