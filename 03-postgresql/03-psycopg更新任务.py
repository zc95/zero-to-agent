"""用 Psycopg 3 按编号把一条任务标记为已完成。"""

# 在仓库根目录的终端运行。输入上一节返回的任务编号。
# .venv/bin/python "03-postgresql/03-psycopg更新任务.py"

# psycopg：连接 PostgreSQL 并执行数据库操作的驱动。
import psycopg


def complete_task(task_id):
    """把指定任务标记为已完成。找到时返回更新后的记录，找不到时返回 None。"""
    # UPDATE 表示「更新」，public.tasks 是要更新的任务表。
    # SET 表示「设为」，done = true 把这条任务的完成状态设为已完成。
    # WHERE 决定更新哪一行。id = %s 按编号筛选，%s 是给 Python 参数留的位置。
    # id 是主键，这个条件最多匹配一行。省略 WHERE 会更新整张表。
    # RETURNING 取回更新后的编号、标题和完成状态。
    query = """
        UPDATE public.tasks
        SET done = true
        WHERE id = %s
        RETURNING id, title, done;
    """

    # psycopg.connect() 连接本机的 agent_learning，as conn 让块内用 conn 操作连接。
    with psycopg.connect(host="localhost", port=5432, dbname="agent_learning") as conn:
        # (task_id,) 是只有一个元素的元组，编号会绑定到 SQL 里的 %s。
        cursor = conn.execute(query, (task_id,))
        # 有匹配的行就取回一个元组。编号不存在时，没有行可取，结果是 None。
        task = cursor.fetchone()

    # 正常走出 with 时，Psycopg 会提交更新并关闭连接。块内抛出异常时会回滚。
    return task


# input() 读取字符串，int() 将它转换为数据库使用的整数编号。
task_id = int(input("请输入第 02 节新增的任务编号："))
print(complete_task(task_id))
