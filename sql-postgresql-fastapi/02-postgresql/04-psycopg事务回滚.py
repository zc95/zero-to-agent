"""让同一事务里的第二次写入失败，再验证第一次写入也被撤销。"""

# 在仓库根目录的终端运行，练习库里需要已有 public.tasks 表。
# python/.venv/bin/python "sql-postgresql-fastapi/02-postgresql/04-psycopg事务回滚.py"

import psycopg


def demonstrate_rollback():
    # INSERT INTO 新增一条任务。RETURNING id 取回数据库生成的编号。
    insert_task = "INSERT INTO public.tasks (title) VALUES (%s) RETURNING id"
    task_id = None

    # try 表示尝试执行下面的代码。except 写在 with 外面，让连接先处理异常并回滚。
    try:
        with psycopg.connect(host="localhost", port=5432, dbname="agent_learning") as conn:
            # Psycopg 默认在第一条 SQL 执行时开启事务。下面两次写入用同一个连接。
            cursor = conn.execute(insert_task, ("事务回滚练习",))
            row = cursor.fetchone()
            # 查询只返回 id 一列。row[0] 取这个元组里的第一个值。
            task_id = row[0]
            print(f"第一次 INSERT 执行成功，任务编号是 {task_id}，此时还没提交。")

            # Python 的 None 作为 SQL 参数传入时会变成 NULL，表示缺少值。
            # title 有 NOT NULL 约束，第二次 INSERT 会触发 NotNullViolation。
            conn.execute(insert_task, (None,))
            # 如果练习表的约束被改过，主动抛出异常也能让这个实验回滚。
            raise RuntimeError("练习要求 public.tasks.title 具有 NOT NULL 约束")
    except psycopg.errors.NotNullViolation:
        if task_id is None:
            raise  # 如果第一次 INSERT 就失败，把异常继续抛出去。
        print("第二次 INSERT 失败，连接已经回滚这次事务。")

    # 开一个新连接，按刚才的编号查任务，验证其他连接最终能看到什么。
    with psycopg.connect(host="localhost", port=5432, dbname="agent_learning") as conn:
        cursor = conn.execute("SELECT id FROM public.tasks WHERE id = %s", (task_id,))
        row = cursor.fetchone()

    # fetchone() 查不到行时返回 None。这里预期打印 None。
    print("回滚后查第一条任务，结果是", row)


if __name__ == "__main__":
    demonstrate_rollback()
