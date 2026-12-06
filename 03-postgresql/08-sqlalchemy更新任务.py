"""用 SQLAlchemy 2.0 的 ORM 把已有任务标记为完成。"""

# 在仓库根目录的终端运行。示例更新之前用 Psycopg 新增的 9 号任务。
# .venv/bin/python "03-postgresql/08-sqlalchemy更新任务.py"

# Text：表示数据库中的文本列类型；create_engine：创建数据库连接引擎。
from sqlalchemy import Text, create_engine
# DeclarativeBase：为 SQLAlchemy 的 ORM 模型提供基类；Mapped：标注 ORM 属性对应的数据类型；Session：管理数据库查询、写入和事务；mapped_column：配置 ORM 属性对应的数据库列。
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column


# 沿用前两节的模型定义，方便单独运行本文件。
class Base(DeclarativeBase):
    pass


class Task(Base):
    # 表名为 tasks。
    __tablename__ = "tasks"
    # 模式为 public，表名和模式合起来对应已有的 public.tasks。
    __table_args__ = {"schema": "public"}

    # id 是主键。
    id: Mapped[int] = mapped_column(primary_key=True)
    # title 是文本。
    title: Mapped[str] = mapped_column(Text)
    # done 是布尔值，表示任务是否完成。
    done: Mapped[bool]


engine = create_engine("postgresql+psycopg://localhost:5432/agent_learning")
# task_id 是要修改的任务编号。要改其他练习任务时，在这里换编号。
task_id = 9

with Session(engine) as session:
    # 1. get(模型类, 主键值) 查出已有任务。查不到时会返回 None。
    task = session.get(Task, task_id)
    if task is None:
        print("找不到任务，编号是", task_id)
    else:
        # 2. 先记下旧值，再把对象的 done 属性设为 True，就像 JS 里的 task.done = true。
        # 这个对象是当前会话查出来的，SQLAlchemy 会跟踪属性变化。这里省略 add()。
        previous_done = task.done
        task.done = True

        # 3. commit() 会把待保存的变化发给数据库，再提交事务。
        # 这次如果状态有变化，SQLAlchemy 会生成类似 UPDATE ... SET done = true WHERE id = 9 的语句。
        session.commit()

        # 4. 打印修改前后的状态。任务已经完成时重跑，会看到 True → True。
        print("任务编号", task.id)
        print("完成状态", previous_done, "→", task.done)
