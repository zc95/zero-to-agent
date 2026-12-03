"""用 Psycopg 3 新增一条任务，并取回数据库生成的任务编号。"""

# 在仓库根目录的终端运行。先确认 agent_learning 里已经建好 public.tasks 表。
# python/.venv/bin/python "sql-postgresql-fastapi/02-postgresql/02-psycopg新增任务.py"
# 每运行一次都会新增一行。第一次练习先运行一次，再去 DBeaver 查看结果。

import psycopg


def create_task(title):
    """接收一个任务标题，新增任务，并返回新任务的编号、标题和完成状态。"""
    # INSERT INTO 表示「插入到」。public.tasks 是目标表，(title) 表示只填写标题列。
    # VALUES 后面的 (%s) 表示这一行的标题稍后由 Python 传入。
    # id 由数据库生成，省略 done 时，表的 DEFAULT false 会把它设为未完成。
    # RETURNING 表示「返回」，后面列出要从刚插入的那一行取回的列。
    query = """
        INSERT INTO public.tasks (title)
        VALUES (%s)
        RETURNING id, title, done;
    """

    # 沿用上一节的连接写法。with 管理连接，as conn 给连接取一个可在块内使用的名字。
    with psycopg.connect(host="localhost", port=5432, dbname="agent_learning") as conn:
        # execute 接收 SQL 和参数。这里 (title,) 是只有一个元素的元组，对应一个 %s。
        cursor = conn.execute(query, (title,))
        # fetchone() 从 RETURNING 的结果里取一行，按列的顺序得到一个元组。
        task = cursor.fetchone()

    # 正常离开 with 时，Psycopg 先提交写入，再关闭连接。块内发生异常时会回滚。
    # RETURNING 负责取值，事务提交后，DBeaver 的连接才能查到新任务。
    return task


if __name__ == "__main__":
    # create_task(...) 把标题传给上面的函数。print 显示已经提交的新任务。
    # 预期看到 (数据库生成的编号, '用 Python 新增任务', False)。
    print(create_task("用 Python 新增任务"))
