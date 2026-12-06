"""用 relationship() 通过任务对象读取它所属的分类。"""

# 在仓库根目录的终端运行。先完成 SQL 07，准备分类表和任务的 category_id 列。
# .venv/bin/python "03-postgresql/15-sqlalchemy模型关系.py"

# ForeignKey：声明数据库外键约束；Text：表示数据库中的文本列类型；create_engine：创建数据库连接引擎。
from sqlalchemy import ForeignKey, Text, create_engine
# DeclarativeBase：为 SQLAlchemy 的 ORM 模型提供基类；Mapped：标注 ORM 属性对应的数据类型；Session：管理数据库查询、写入和事务；mapped_column：配置 ORM 属性对应的数据库列；relationship：声明 ORM 模型之间的关联。
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship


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
    # ForeignKey 告诉 SQLAlchemy，任务的分类编号引用的是分类表的主键。
    category_id: Mapped[int | None] = mapped_column(
        ForeignKey("public.task_categories.id")
    )
    # relationship() 根据上面的外键找到两个模型怎么关联，让 task.category 能拿到分类对象。
    # 这是 Python 里的关联属性，数据库里保存的列是上面的 category_id。
    category: Mapped[TaskCategory | None] = relationship()


engine = create_engine("postgresql+psycopg://localhost:5432/agent_learning")


# task_id 是任务自己的主键。查到任务后，再用它的 category_id 去找分类。
task_id = 1

# 在新会话里，下面的对象访问通常对应两次查询。
# SELECT id, title, category_id FROM public.tasks WHERE id = 1;
# SELECT id, name FROM public.task_categories WHERE id = <上一步查出的 category_id>;

with Session(engine) as session:
    # 先按任务的主键查出 Task 对象，查不到时返回 None。
    task = session.get(Task, task_id)
    if task is None:
        print("找不到任务，编号是", task_id)
    else:
        # 默认按需加载。第一次访问 category 时，会话可以按分类编号读取关联对象。
        # 任务没有分类编号时，category 是 None。
        category = task.category
        print("任务标题", task.title)
        # 先判断 category 有没有值。有对象时才能读取它的 name，否则显示「未分类」。
        print("任务分类", category.name if category is not None else "未分类")

# 如果沿用 SQL 07 的示例数据，1 号任务的分类是「SQL 基础」。
# 想看未分类的情况，可以把 task_id 换成 12 节结果里分类名称是 None 的任务编号。
