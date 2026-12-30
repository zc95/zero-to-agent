# PostgreSQL

本章用 Psycopg 3 练习参数化查询与事务，再用 SQLAlchemy 2.0 实现任务增删改查、分页、联表、聚合和模型关系。

## 运行

先按 [SQL 章节](../02-sql/README.md#运行顺序)准备练习库。脚本连接 `localhost:5432/agent_learning`，未指定用户名和密码。可按本机配置设置 `PGUSER` 和 PostgreSQL 密码文件。

在仓库根目录安装依赖并运行第一节。后续脚本按编号运行，其中的写入会修改练习数据。

```sh
.venv/bin/python -m pip install 'psycopg[binary]' 'SQLAlchemy>=2.0,<2.1'
.venv/bin/python '03-postgresql/01-psycopg参数化查询.py'
```

第 02 节打印的元组中，第一项是新任务的编号。第 03 节输入这个编号完成任务，第 05 节用同一编号核对状态。第 08 节改用第 07 节打印的新增任务编号。重复运行和事务回滚都可能改变后续编号，以本次输出为准。

## 基本概念

- **模式（Schema）** 是数据库内组织表等对象的命名空间。`public.tasks` 分别表示模式名和表名。
- **索引** 帮助数据库定位数据。**执行计划** 描述数据库准备如何执行查询，可用 `EXPLAIN` 查看。
- **行锁** 协调并发事务对同一行的修改。`SELECT ... FOR UPDATE` 可以在查询时锁定选中的行。
- **Psycopg** 是 Python 连接 PostgreSQL 的驱动，支持参数化执行 SQL。
- **SQLAlchemy** 是 Python 数据库工具包。**ORM（对象关系映射）** 将表、行和列分别映射为类、对象和属性。
- **Engine** 管理数据库连接，**Session** 管理一次或一组 ORM 操作与事务。`flush()` 将待处理的写入发送到数据库，`commit()` 提交事务。
- **数据库迁移** 用版本化的方式管理表结构变化，Alembic 是 SQLAlchemy 常用的迁移工具。

## 参考文档

- [PostgreSQL 18 手册](https://www.postgresql.org/docs/18/index.html)
- [执行计划](https://www.postgresql.org/docs/18/using-explain.html)
- [表锁与行锁](https://www.postgresql.org/docs/18/explicit-locking.html)
- [Psycopg 基础用法](https://www.psycopg.org/psycopg3/docs/basic/index.html)
- [SQLAlchemy ORM 快速入门](https://docs.sqlalchemy.org/en/20/orm/quickstart.html)
- [SQLAlchemy 查询与联表](https://docs.sqlalchemy.org/en/20/orm/queryguide/select.html)
- [SQLAlchemy 会话](https://docs.sqlalchemy.org/en/20/orm/session_basics.html)
- [Alembic 迁移教程](https://alembic.sqlalchemy.org/en/latest/tutorial.html)
