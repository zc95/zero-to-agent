"""统计每个分类里的任务数，同时保留没有任务的分类。"""

# 在仓库根目录的终端运行。先完成 SQL 07，准备分类表和任务的 category_id 列。
# .venv/bin/python "03-postgresql/14-sqlalchemy联表分组统计.py"

# Text：表示数据库中的文本列类型；create_engine：创建数据库连接引擎；func：调用数据库函数，例如统计数量；select：构造数据库查询语句。
from sqlalchemy import Text, create_engine, func, select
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
    # 分类编号可以是整数，也可以是 None，表示任务还没分配分类。
    category_id: Mapped[int | None]


engine = create_engine("postgresql+psycopg://localhost:5432/agent_learning")


# 对应 SQL。这一次让分类表做左表，因为目标是保留每一个分类。
# SELECT c.id, c.name, COUNT(t.id) AS task_count
# FROM public.task_categories AS c
# LEFT JOIN public.tasks AS t ON c.id = t.category_id
# GROUP BY c.id, c.name ORDER BY c.id;

# outerjoin() 让没有任务的分类也留在结果里。此时右表的任务编号是 NULL。
# COUNT(t.id) 只数编号有值的任务，所以空分类是 0。COUNT(*) 会把这行也算进去。
# 同时按分类编号和名称分组。即使两条分类同名，只要编号不同就会分开统计。
statement = (
    select(TaskCategory.id, TaskCategory.name, func.count(Task.id).label("task_count"))
    # 12 从任务表开始，这里从分类表开始，才能保留没有任务的分类。
    .select_from(TaskCategory)
    .outerjoin(Task, TaskCategory.id == Task.category_id)
    .group_by(TaskCategory.id, TaskCategory.name)
    .order_by(TaskCategory.id)
)

with Session(engine) as session:
    # execute() 执行查询，all() 取出所有结果行。每行是分类编号、分类名称和任务数。
    for category_id, category_name, task_count in session.execute(statement).all():
        print(category_id, category_name, task_count)

# 如果沿用 SQL 07 的示例数据，「SQL 基础」是 2，「进阶练习」是 0。
# 没有分类的任务不属于任何一个分类，所以不会计入这里的数量。
