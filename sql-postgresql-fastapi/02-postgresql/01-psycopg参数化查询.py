"""用 Psycopg 3 连接本地 PostgreSQL，按编号查一条任务。"""

# 下面两条命令在仓库根目录的终端运行。python/.venv/bin/python 是项目虚拟环境的解释器。
# -m pip 表示用这个解释器运行 pip。psycopg[binary] 会一并安装预编译组件。
# 安装一次依赖：
# python/.venv/bin/python -m pip install 'psycopg[binary]'
# 运行本文件：
# python/.venv/bin/python "sql-postgresql-fastapi/02-postgresql/01-psycopg参数化查询.py"

# import 表示导入模块。psycopg 是 Python 和 PostgreSQL 之间的驱动。
import psycopg


def get_task(task_id):
    """按任务编号查一行。找到时返回元组，找不到时返回 None。"""
    # def 定义函数。调用 get_task(4) 时，括号里的 task_id 就是 4。
    # query 是变量名。三引号把多行 SQL 存成一个字符串，稍后交给 execute 执行。
    # SELECT 选择任务编号、标题、完成状态。FROM public.tasks 指定读取任务表。
    # WHERE id = %s 按编号筛选。%s 是 Psycopg 的参数占位符，编号稍后单独传入。
    query = """
        SELECT id, title, done
        FROM public.tasks
        WHERE id = %s;
    """

    # psycopg.connect() 连接 PostgreSQL，成功后返回连接对象。
    # host 是主机，localhost 表示本机。port 是服务端口，dbname 是数据库名。
    # host="localhost" 是给名为 host 的参数传值。这里省略 user，使用默认连接用户名。
    # 如果服务端要求密码，可以通过 password 参数提供。
    # with 让连接对象管理下面缩进的代码。as conn 用变量 conn 接收进入 with 时得到的连接。
    # conn 是 connection（连接）的缩写。也可以先写 conn = psycopg.connect(...)，再写 with conn:。
    # with 这一行末尾的冒号表示接下来是缩进的代码块。
    # 离开 with 时，未结束的事务在正常退出时提交，出现异常时回滚，随后关闭连接。
    # 下面的 return 也会触发关闭。单独用等号给 conn 赋值时，需要自行安排关闭。
    with psycopg.connect(host="localhost", port=5432, dbname="agent_learning") as conn:
        # conn.execute() 通过 conn 执行 SQL。第一个参数是 SQL，第二个参数用来提供占位符的值。
        # get_task(4) 会把 (4,) 传给 execute。末尾逗号让它成为只装一个值的元组。
        # Psycopg 把 4 绑定到 SQL 里的 %s，PostgreSQL 会把 4 当作要查找的任务编号。
        # execute 返回游标对象。cursor 是我们给它取的变量名，也可以改成 task_cursor。
        cursor = conn.execute(query, (task_id,))

        # fetchone() 从游标读取一行。id 是主键，所以查询最多匹配一行。
        # 找到时返回按 SELECT 顺序排列的元组，例如 (4, "练习分页", True)。
        # 查不到时返回 None。return 把结果交回函数的调用处。
        return cursor.fetchone()


# 直接运行本文件时，__name__ 的值是 "__main__"，会执行下面的演示。
if __name__ == "__main__":
    # Python 先执行 get_task(4)，再由 print() 把返回值显示在终端。
    # 可以换成表里另一个任务编号再运行，也可以用不存在的编号观察 None。
    print(get_task(4))
