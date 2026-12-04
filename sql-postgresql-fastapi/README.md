# SQL、PostgreSQL 与 FastAPI

本章用同一张任务表练习数据库读写。可以在 DBeaver 里手写 SQL，也可以通过 Python 的 Psycopg 或 SQLAlchemy 操作 PostgreSQL。FastAPI 把这些操作提供成 HTTP 接口。

## SQL

SQL 是查询和修改关系型数据库的语言。下面用 `public.tasks` 表里的任务作例子。

### 表与约束

- `CREATE TABLE` 创建表。每一列可以指定类型，例如 `integer` 存整数、`text` 存文字、`boolean` 存完成状态。
- `PRIMARY KEY` 唯一标识一行，例如任务编号 `id`。
- `REFERENCES` 定义外键，例如任务的 `category_id` 指向分类表的 `id`。
- `NOT NULL` 要求列有值。省略某列时，`DEFAULT` 提供默认值，例如新增任务时把 `done` 设为 `false`。

### 查询与修改

- `SELECT` 指定返回哪些列，`FROM` 指定从哪张表读取，`WHERE` 指定筛选条件。
- `ORDER BY` 排序，`LIMIT` 限制返回多少行，`OFFSET` 跳过开头的行。分页时先确定排序。
- `JOIN ... ON ...` 按条件联表，例如用分类编号匹配任务和分类。`GROUP BY` 分组，`COUNT(*)` 计数，`HAVING` 筛选分组后的结果。
- `INSERT` 新增行，`UPDATE` 更新行，`DELETE` 删除行。更新和删除用 `WHERE` 限定范围。
- `RETURNING` 取回刚写入的值，例如 `INSERT ... RETURNING id` 取回 PostgreSQL 生成的新编号。

### 事务

- `BEGIN` 开始一笔事务，把多条 SQL 放在一起。
- `COMMIT` 提交事务，保存这组改动。
- `ROLLBACK` 撤销这组尚未提交的改动。
- `SAVEPOINT before_optional_step` 在事务中设一个保存点。`ROLLBACK TO SAVEPOINT before_optional_step` 只撤销保存点之后的改动。保存点之前的改动还在事务里，最后仍需 `COMMIT` 才会保存。

**官方文档**

- [SQL 基础教程（官方英文）](https://www.postgresql.org/docs/18/tutorial-sql.html)
- [事务保存点（官方英文）](https://www.postgresql.org/docs/18/sql-savepoint.html)

## PostgreSQL

PostgreSQL 保存数据并执行 SQL。我们的 `agent_learning` 是**数据库**，`public` 是数据库里的**模式**，`tasks` 和 `task_categories` 是模式里的**表**。`public.tasks` 就是用「模式名.表名」指定要操作的表。

### 锁

- PostgreSQL 更新一行时会自动加行锁。如果另一笔事务也修改同一行，通常要等持锁事务结束。
- 在同一笔事务里需要先读取一行再根据读到的值决定怎么更新，可以用 `SELECT ... FOR UPDATE` 在读取时锁住这行。其他事务的普通 `SELECT` 仍可以读取已提交的版本。

### 索引与执行计划

- `CREATE INDEX` 给某列建索引。数据库可以用它更快定位记录，例如按编号查任务。
- `EXPLAIN` 显示数据库打算怎么查。`Seq Scan` 表示顺序扫描，`Index Scan` 或 `Bitmap Index Scan` 表示计划里使用了索引。
- `EXPLAIN ANALYZE` 实际执行语句，并显示实际行数和耗时。单独执行的 `ANALYZE` 则用来收集表的统计信息，帮助数据库估计查询会匹配多少行。

**官方文档**

- [PostgreSQL 18 手册（官方英文）](https://www.postgresql.org/docs/18/index.html)
- [表锁与行锁（官方英文）](https://www.postgresql.org/docs/18/explicit-locking.html)
- [执行计划说明（官方英文）](https://www.postgresql.org/docs/18/using-explain.html)

## DBeaver

DBeaver 是图形客户端，可以连接 PostgreSQL、查看表结构和数据、执行 SQL。

- **找表时**，展开 `agent_learning → 模式 → public → 表 → tasks`，双击表名后切到「数据」查看记录。
- **执行 SQL 时**，把光标放到要执行的语句里，按 `⌘ + Enter` 执行当前语句。
- **核对写入时**，在「数据」页刷新，查看 Python 脚本提交的新增或更新。
- 在 **`Auto` 自动提交模式**下，单独执行的写入语句成功后会自动提交。手动执行 `BEGIN` 后，可以用 `COMMIT` 或 `ROLLBACK` 结束该事务。

**官方文档**

- [SQL 编辑器（官方英文）](https://dbeaver.com/docs/dbeaver/SQL-Editor/)
- [执行 SQL（官方英文）](https://dbeaver.com/docs/dbeaver/SQL-Execution/)

## Psycopg 3

Psycopg 是 Python 连接 PostgreSQL 的驱动。SQL 仍由自己写，Python 通过驱动执行它并读取结果。

- `psycopg.connect(...)` 建立连接。`with psycopg.connect(...) as conn:` 在正常退出时提交尚未结束的事务，异常退出时回滚，随后关闭连接。
- `conn.execute(query, (10,))` 执行 SQL，并把编号 `10` 绑定到查询里的 `%s`。`(10,)` 是只有一个元素的元组。
- `cursor.fetchone()` 读取一行，通常得到一个元组。没有下一行可读时返回 `None`。

**官方文档**

- [参数化查询（官方英文）](https://www.psycopg.org/psycopg3/docs/basic/params.html)
- [事务管理（官方英文）](https://www.psycopg.org/psycopg3/docs/basic/transactions.html)

## SQLAlchemy 2.0

SQLAlchemy 是 Python 数据库工具包。它的 **ORM（对象关系映射）**把表对应到类、行对应到对象、列对应到属性。例如，`Task` 对应 `public.tasks`，查出一条任务后可以用 `task.title` 取标题。

### 模型、连接与会话

- `DeclarativeBase` 用来定义模型共用的基类。我们的 `Base` 继承它，`Task` 再继承 `Base`。
- `__tablename__` 指定表名，`__table_args__ = {"schema": "public"}` 指定模式。`Mapped[int]` 标注映射属性的类型，`mapped_column(primary_key=True)` 指定主键。
- `create_engine(...)` 配置数据库连接。连接地址以 `postgresql+psycopg` 开头时，SQLAlchemy 通过 Psycopg 访问 PostgreSQL。
- `Session(engine)` 创建一次 ORM 操作的会话。`with Session(engine) as session:` 用完会自动关闭会话。`sessionmaker()` 可以生成配置相同的多个独立会话。

### 查询

- `session.get(Task, 10)` 按主键取一条记录，查不到返回 `None`。
- `select(Task)` 构造查询，`where()` 加条件，`order_by()` 确定结果顺序。
- `session.refresh(task)` 主动从数据库重新读取对象的属性。
- `session.scalars(statement).all()` 执行查询并收集任务对象，没有匹配项时得到空列表 `[]`。
- `session.execute(statement).all()` 保留每行选出的所有项，适合一次取出任务标题和分类名称等多列。

下面这段查询会找出未完成的任务并按编号排序。

```python
statement = select(Task).where(Task.done.is_(False)).order_by(Task.id)
tasks = session.scalars(statement).all()
```

### 新增

- 创建 `Task(...)` 对象，再用 `session.add(task)` 登记准备写入的对象。
- 提交后可以用 `task.id` 读取数据库生成的编号。

### 更新

- 先用 `session.get(Task, task_id)` 查到已有任务，再给属性赋值，例如 `task.done = True`。
- 会话会跟踪这个对象的属性变化，提交时把改动写回数据库。

### 删除

- `session.delete(task)` 接收任务对象，并登记待删除的记录。
- 提交后可以用新会话按原编号查询。查不到时，`session.get()` 返回 `None`。

### 分页

- `order_by(Task.id)` 先确定稳定的排序。`limit(page_size)` 限定每页最多几条，`offset((page_number - 1) * page_size)` 跳过前面各页。
- 页码从 `1` 开始时，每页 `2` 条的第 `2` 页会跳过前 `2` 条，从第 `3` 条开始取。

### 联表

- `select_from(Task)` 指定从任务表开始。`.join(TaskCategory, Task.category_id == TaskCategory.id)` 按分类编号匹配，只返回匹配成功的任务。
- `.outerjoin(...)` 生成左联表，保留左表所有行。从任务表出发时，没有分类的任务仍会出现，分类名称读到 Python 是 `None`。
- `TaskCategory.name.label("category_name")` 给查询结果中的分类名称起别名，对应 SQL 的 `AS category_name`。

### 分组统计

- `.group_by(Task.done)` 按完成状态分组，`func.count()` 对应 `COUNT(*)`，统计每组的行数。
- 统计各分类的任务数时，从分类表左连接任务表，按分类编号和名称分组。`func.count(Task.id)` 只统计有任务编号的行，没有任务的分类得到 `0`。
- `.having(...)` 筛选分组统计之后的结果，例如只保留任务数大于 `2` 的分类。

### 模型关系

- `ForeignKey("public.task_categories.id")` 声明任务的分类编号引用分类表的主键。
- `relationship()` 定义对象之间的关联。`task.category_id` 是分类编号，`task.category` 是关联的分类对象，可以继续用 `task.category.name` 取名称。没有分类时，`task.category` 是 `None`。

### 事务

- `Session` 默认会在数据库操作开始时自动开启事务，可以用 `session.commit()` 手动提交，也可以用 `with session.begin():` 管理提交与回滚。
- `session.flush()` 把待处理的写入发给数据库，这些写入仍然可以回滚。
- `session.commit()` 会先发送尚未发出的写入，再提交事务。`session.rollback()` 撤销当前事务尚未提交的写入。
- `with session.begin():` 管理一组操作。正常退出时自动提交，异常退出时自动回滚。
- 在事务内执行带 `.with_for_update()` 的 `select()` 会发出 `SELECT ... FOR UPDATE`，由 PostgreSQL 锁住所选的行。

### 表结构与索引

- `Base.metadata.create_all(engine)` 创建模型定义中缺少的表。已有表的结构变更可以用 Alembic 记录并执行，例如给任务表加一列。
- `mapped_column(index=True)` 声明单列索引。`Index(...)` 可以指定索引名称，也可以同时使用多列。已有表要用迁移或 `CREATE INDEX` 实际建索引。
- SQLAlchemy 发出查询后，由 PostgreSQL 决定是否使用已有索引。查询计划可以用 `EXPLAIN` 查看。

**官方文档**

- [ORM 快速入门（官方英文）](https://docs.sqlalchemy.org/en/20/orm/quickstart.html)
- [ORM 列表和联表查询（官方英文）](https://docs.sqlalchemy.org/en/20/orm/queryguide/select.html)
- [SELECT、联表和分组统计（官方英文）](https://docs.sqlalchemy.org/en/20/tutorial/data_select.html)
- [ORM 模型关系（官方英文）](https://docs.sqlalchemy.org/en/20/orm/basic_relationships.html)
- [会话与事务提交（官方英文）](https://docs.sqlalchemy.org/en/20/orm/session_basics.html)
- [with_for_update()（官方英文）](https://docs.sqlalchemy.org/en/20/core/selectable.html#sqlalchemy.sql.expression.Select.with_for_update)
- [ORM 新增、更新和删除数据（官方英文）](https://docs.sqlalchemy.org/en/20/tutorial/orm_data_manipulation.html)
- [PostgreSQL 与 Psycopg 驱动配置（官方英文）](https://docs.sqlalchemy.org/en/20/dialects/postgresql.html#psycopg)
- [索引定义（官方英文）](https://docs.sqlalchemy.org/en/20/core/constraints.html#indexes)
- [Alembic 迁移教程（官方英文）](https://alembic.sqlalchemy.org/en/latest/tutorial.html)

## FastAPI

FastAPI 是用 Python 写 HTTP 接口的框架。任务接口通过 SQLAlchemy 读写 PostgreSQL，并把查询结果和新增的任务以 JSON 返回。

- **路由**把请求方法和路径对应到 Python 函数。例如 `@app.get("/tasks")` 会把 `GET /tasks` 注册给下面的函数。
- **路径参数**可以传任务编号，查询参数可以传筛选条件，请求体可以传待新增的任务数据。
- **响应**可以直接返回 Python 列表和字典，FastAPI 会转换为 JSON。
- `fastapi dev` 启动本地开发服务。打开 `/docs` 可以查看和试跑应用里的接口。

### 请求体与响应模型

- Pydantic 的 `BaseModel` 定义 JSON 结构。用类型标注声明字段类型，用 `Field()` 设置长度限制、字段说明和示例。
- `Body(description=...)` 描述整个请求体。提交的 JSON 不符合请求模型时，FastAPI 默认返回 `422`。
- `response_model` 声明返回结构。`list[TaskResponse]` 表示返回一个任务列表，`TaskResponse` 表示返回一条任务。
- `status_code` 指定成功状态码，例如 `201` 表示创建成功。`tags`、`summary`、`description` 和 `response_description` 分别定义文档分组、接口标题、详细说明和成功响应说明。

### 读取数据库

- 应用共用一个 `Engine`。每次请求用 `with Session(engine) as session:` 建立自己的会话，查询完成后关闭。
- `select(Task).order_by(Task.id)` 按任务编号读取记录。`session.scalars(statement).all()` 把查询结果收成 ORM 对象列表。
- SQLAlchemy 的 `Task` 描述表的映射，Pydantic 的 `TaskResponse` 描述 JSON 响应。`ConfigDict(from_attributes=True)` 允许 `TaskResponse.model_validate(task)` 从 ORM 对象的属性取值。

### 写入数据库

- `POST /tasks` 先按请求模型校验标题，再创建 `Task` 对象。`session.add(task)` 登记新增，`session.commit()` 把写入提交到数据库。
- `session.refresh(task)` 会主动重读这条记录。接口可以用响应模型返回数据库生成的编号和已保存的字段。

**官方文档**

- [FastAPI 教程（官方中文）](https://fastapi.tiangolo.com/zh/tutorial/)
- [第一个接口与交互式文档（官方中文）](https://fastapi.tiangolo.com/zh/tutorial/first-steps/)
- [请求体（官方中文）](https://fastapi.tiangolo.com/zh/tutorial/body/)
- [响应模型（官方中文）](https://fastapi.tiangolo.com/zh/tutorial/response-model/)
- [Pydantic 模型与对象属性读取（官方英文）](https://pydantic.dev/docs/validation/latest/concepts/models/#arbitrary-class-instances)
- [接口标签、描述与状态码（官方中文）](https://fastapi.tiangolo.com/zh/tutorial/path-operation-configuration/)
- [SQL 关系型数据库（官方中文）](https://fastapi.tiangolo.com/zh/tutorial/sql-databases/)
