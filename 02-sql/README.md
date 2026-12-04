# SQL

SQL 是查询和修改关系型数据库的语言。下面用 `public.tasks` 表里的任务作例子。

## 表与约束

- `CREATE TABLE` 创建表。每一列可以指定类型，例如 `integer` 存整数、`text` 存文字、`boolean` 存完成状态。
- `PRIMARY KEY` 唯一标识一行，例如任务编号 `id`。
- `REFERENCES` 定义外键，例如任务的 `category_id` 指向分类表的 `id`。
- `NOT NULL` 要求列有值。省略某列时，`DEFAULT` 提供默认值，例如新增任务时把 `done` 设为 `false`。

## 查询与修改

- `SELECT` 指定返回哪些列，`FROM` 指定从哪张表读取，`WHERE` 指定筛选条件。
- `ORDER BY` 排序，`LIMIT` 限制返回多少行，`OFFSET` 跳过开头的行。分页时先确定排序。
- `JOIN ... ON ...` 按条件联表，例如用分类编号匹配任务和分类。`GROUP BY` 分组，`COUNT(*)` 计数，`HAVING` 筛选分组后的结果。
- `INSERT` 新增行，`UPDATE` 更新行，`DELETE` 删除行。更新和删除用 `WHERE` 限定范围。
- `RETURNING` 取回刚写入的值，例如 `INSERT ... RETURNING id` 取回 PostgreSQL 生成的新编号。

## 事务

- `BEGIN` 开始一笔事务，把多条 SQL 放在一起。
- `COMMIT` 提交事务，保存这组改动。
- `ROLLBACK` 撤销这组尚未提交的改动。
- `SAVEPOINT before_optional_step` 在事务中设一个保存点。`ROLLBACK TO SAVEPOINT before_optional_step` 只撤销保存点之后的改动。保存点之前的改动还在事务里，最后仍需 `COMMIT` 才会保存。

**官方文档**

- [SQL 基础教程（官方英文）](https://www.postgresql.org/docs/18/tutorial-sql.html)
- [事务保存点（官方英文）](https://www.postgresql.org/docs/18/sql-savepoint.html)

## DBeaver

DBeaver 是图形客户端，可以连接 PostgreSQL、查看表结构和数据、执行 SQL。

- **找表时**，展开 `agent_learning → 模式 → public → 表 → tasks`，双击表名后切到「数据」查看记录。
- **执行 SQL 时**，把光标放到要执行的语句里，按 `⌘ + Enter` 执行当前语句。
- **核对写入时**，在「数据」页刷新，查看 Python 脚本提交的新增或更新。
- 在 **`Auto` 自动提交模式**下，单独执行的写入语句成功后会自动提交。手动执行 `BEGIN` 后，可以用 `COMMIT` 或 `ROLLBACK` 结束该事务。

**官方文档**

- [SQL 编辑器（官方英文）](https://dbeaver.com/docs/dbeaver/SQL-Editor/)
- [执行 SQL（官方英文）](https://dbeaver.com/docs/dbeaver/SQL-Execution/)
