"""把两次写入放进同一笔事务，模拟失败并验证两条记录都被撤销。"""

# 在仓库根目录的终端运行。两条演示记录都会回滚。
# .venv/bin/python "03-postgresql/16-sqlalchemy事务回滚.py"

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


# Exception 是 Python 的异常基类。继承它可定义一个专用异常，供 except 精确捕获。
class RollbackDemoError(Exception):
    pass


# tuple[int, ...] 表示由整数构成的元组，... 表示元素个数不限。()
# 是空元组。先用它初始化，等两条 INSERT 执行完再填入编号。
task_ids: tuple[int, ...] = ()

with Session(engine) as session:
    # 外层 with 管会话的关闭，内层 with 管事务的提交和回滚。
    # try 写在事务块外面，让异常先穿过事务块并触发回滚，再由 except 接住。
    try:
        with session.begin():
            first_task = Task(title="事务练习第一条", done=False)
            second_task = Task(title="事务练习第二条", done=False)
            session.add(first_task)
            session.add(second_task)

            # flush() 把两条 INSERT 发给数据库，但事务还没提交。
            session.flush()
            # 圆括号里的两个值用逗号隔开，组成一个元组。先把编号留给回滚后的查询。
            task_ids = (first_task.id, second_task.id)
            print("提交前，两条任务已取得编号", task_ids)

            # 正常离开事务块会自动提交。这里主动抛出异常，演示自动回滚。
            raise RollbackDemoError("模拟后续步骤失败")
    # raise 主动抛出异常。走到下面的 except 时，内层 with 已经回滚完了。
    # as error 把捕获到的异常取名为 error，print() 可以显示它附带的消息。
    except RollbackDemoError as error:
        print("事务已回滚", error)

# 换一个会话验证。两个编号都应该查不到，分别打印 None。
with Session(engine) as session:
    for task_id in task_ids:
        print("回滚后查询", task_id, session.get(Task, task_id))
