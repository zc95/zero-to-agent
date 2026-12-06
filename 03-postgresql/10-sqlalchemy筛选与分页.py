"""查询第 2 页的待办任务，每页最多显示 2 条。"""

# 在仓库根目录的终端运行。使用已有的 public.tasks 表。
# .venv/bin/python "03-postgresql/10-sqlalchemy筛选与分页.py"

# Text：表示数据库中的文本列类型；create_engine：创建数据库连接引擎；select：构造数据库查询语句。
from sqlalchemy import Text, create_engine, select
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


# page_number 是要看的页码，从 1 开始。这里选第 2 页。
page_number = 2
# page_size 是每页最多显示多少条。这里每页最多 2 条，最后一页可以更少。
page_size = 2

# offset 是要跳过的条数。page_number - 1 算出前面有几页，再乘每页条数。
# 第 1 页跳过 (1 - 1) × 2 = 0 条，第 2 页跳过 (2 - 1) × 2 = 2 条。
offset = (page_number - 1) * page_size

# 对应 SQL。先筛选待办，再排序，最后从排好的结果中取一页。
# SELECT id, title, done FROM public.tasks
# WHERE done IS FALSE ORDER BY id LIMIT 2 OFFSET 2;

# select(Task) 准备查询 Task 对象。括号让这条链式调用可以分多行写。
statement = (
    select(Task)
    # where() 加筛选条件。is_(False) 对应 SQL 的 IS FALSE，只留下待办任务。
    .where(Task.done.is_(False))
    # order_by(Task.id) 按任务编号从小到大排列，分页时每次都按这个顺序取。
    .order_by(Task.id)
    # limit(page_size) 限定这一页最多返回 page_size 条。
    .limit(page_size)
    # offset(offset) 从已筛选并排好序的待办列表里跳过前 offset 条。
    .offset(offset)
)

with Session(engine) as session:
    # scalars(statement) 执行这条查询，从每行取出 Task 对象。all() 把它们收成列表。
    tasks = session.scalars(statement).all()
    # f 字符串会把花括号里的值填进文字。len(tasks) 是这一页实际查到的任务数。
    print(f"第 {page_number} 页，最多 {page_size} 条，本页查到 {len(tasks)} 条")
    # for 每次从列表里取一条任务，用点号访问这条任务的编号和标题。
    for task in tasks:
        print(task.id, task.title)

# 待办足够多时，第 2 页会显示按编号排列的第 3、4 条待办。
# 试着把 page_number 改为 1，能看到前 2 条。超出最后一页时，结果是空列表。
