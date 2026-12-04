# SQL、PostgreSQL 与 FastAPI 基础知识

- [01-sql/](01-sql/) 存放建库、建表、查询、事务和索引等 SQL 实操，按 `00`～`11` 的顺序练习。
- [02-postgresql/](02-postgresql/) 存放 PostgreSQL 的连接和使用练习，从 Python 通过 Psycopg 查询数据库开始。
- [03-fastapi/](03-fastapi/) 用于后续的 HTTP 接口练习。

## PostgreSQL 是什么

PostgreSQL，简称 Postgres，是一个关系型数据库管理系统。它负责保存数据、执行 SQL，并检查数据是否符合表的规则。比如你在 DBeaver 里执行 `SELECT title FROM public.tasks;`，DBeaver 会把这条 SQL 发给 PostgreSQL，由 PostgreSQL 查表，再把结果返回给 DBeaver。

**SQL 是写查询和修改命令的语言，PostgreSQL 是执行这些命令的数据库服务。**

## 练习库里的几层

| 名称 | 在练习里指什么 |
| --- | --- |
| PostgreSQL 服务 | 本机运行的数据库服务，连接地址是 `localhost:5432`。一个服务可以管理多个数据库。 |
| 数据库 | `agent_learning` 是我们的练习库。用 `SELECT current_database();` 能查当前连的是哪个库。 |
| 模式（schema） | 一个数据库里用来组织表的命名空间。我们的表都放在 `public` 模式里。 |
| 表 | `public.tasks` 指 `public` 模式里的 `tasks` 表。另一个表 `public.task_categories` 存分类。 |
| 行和列 | `tasks` 的一行是一条任务。`id`、`title`、`done` 分别是编号、标题和完成状态这三列。 |

在 DBeaver 左侧，外层的 `PostgreSQL@localhost` 是保存的**连接名称**，内层的 `agent_learning` 是实际的**数据库名称**。打开 SQL 文件后，可以看顶部的 `public@agent_learning`，确认目标库和模式。

## 练习里用到的 SQL

| 知识点 | 用任务表理解 |
| --- | --- |
| 建表和改表结构 | `CREATE TABLE` 创建表。`ALTER TABLE ... ADD COLUMN` 给已有的表添加一列。 |
| 数据类型和约束 | `integer` 存整数，`text` 存文字，`boolean` 存 `true` 或 `false`。`NOT NULL` 要求有值，`DEFAULT false` 让省略的完成状态默认为 `false`。 |
| 主键和外键 | 主键 `tasks.id` 唯一标识一条任务。外键 `tasks.category_id` 填写了编号时，该编号必须存在于分类表的 `id` 列。允许为 `NULL` 表示还没分类。 |
| 增删改查 | `INSERT` 新增一行，`SELECT` 查询，`UPDATE` 修改行里的值，`DELETE` 删除行。`WHERE` 指定哪些行符合操作条件。 |
| 排序和分页 | `ORDER BY id` 按编号排序，`LIMIT 2` 最多取两行，`OFFSET 2` 跳过排在最前面的两行。 |
| 联表查询 | `ON t.category_id = c.id` 用任务的分类编号匹配分类表的编号。`INNER JOIN` 保留匹配成功的行，`LEFT JOIN` 还保留左表中没有匹配的行。 |
| 分组统计 | `GROUP BY category_id` 把分类编号相同的任务放进一组。`COUNT(*)` 数每组的行数，`COUNT(列名)` 数该列有值的行。 |
| 事务 | `BEGIN` 开始一组操作，`COMMIT` 一起保存，`ROLLBACK` 一起撤销。练习里两次 `UPDATE` 都能用一次回滚撤销。 |
| 索引和查询计划 | `CREATE INDEX` 给指定列建索引，`EXPLAIN` 显示 PostgreSQL 打算怎么查。见 [索引与执行计划练习](01-sql/11-索引与执行计划.sql)。 |

## 从手写 SQL 到 Python 和 HTTP 接口

- **DBeaver** 是图形客户端，可以写 SQL，也可以直接点开表看数据。**`psql`** 是 PostgreSQL 自带的终端客户端，也能执行同样的 SQL。
- **Psycopg 3** 是 Python 连接 PostgreSQL 的驱动。代码里写 `import psycopg`。例如 `get_task(4)` 会把带 `%s` 占位符的 SQL 和任务编号 `(4,)` 一起交给驱动，由驱动绑定参数，再用 `fetchone()` 取回一行。见 [Psycopg 参数化查询练习](02-postgresql/01-psycopg参数化查询.py)。
- **SQLAlchemy 2.0** 是 Python 数据库工具包。它的 ORM 可以把 `tasks` 表映射到一个 Python 类，读写时操作这个类和它的对象，底层可以继续使用 Psycopg。
- **FastAPI** 是用 Python 写 HTTP 接口的框架。比如前端请求 `GET /tasks/4`，接口调用查任务的函数，再把结果作为 JSON 返回。

## 参考文档

- PostgreSQL · [官方文档主页](https://www.postgresql.org/docs/current/) · [SQL 教程](https://www.postgresql.org/docs/current/tutorial-sql.html) · [18 版官方教程](https://www.postgresql.org/docs/18/tutorial.html) · [18 版中文手册（社区翻译）](https://pgsql.cc/docs/18/index.html) · [psql 官方手册](https://www.postgresql.org/docs/18/app-psql.html)
- DBeaver · [SQL 编辑器官方文档（英文）](https://dbeaver.com/docs/dbeaver/SQL-Editor/)
- Psycopg 3 · [官方文档主页](https://www.psycopg.org/psycopg3/docs/) · [入门](https://www.psycopg.org/psycopg3/docs/basic/usage.html) · [参数化查询](https://www.psycopg.org/psycopg3/docs/basic/params.html) · [事务管理](https://www.psycopg.org/psycopg3/docs/basic/transactions.html)
- SQLAlchemy 2.0 · [官方文档主页](https://docs.sqlalchemy.org/en/20/) · [官方统一教程](https://docs.sqlalchemy.org/en/20/tutorial/) · [统一教程（社区中文翻译）](https://docs.sqlalchemy.org.cn/en/20/tutorial/index.html) · [PostgreSQL 驱动配置](https://docs.sqlalchemy.org/en/20/dialects/postgresql.html#psycopg)
- FastAPI · [官方简体中文教程](https://fastapi.tiangolo.com/zh/tutorial/) · [SQL 关系型数据库（中文）](https://fastapi.tiangolo.com/zh/tutorial/sql-databases/)
