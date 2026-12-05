# PostgreSQL

本章学习 PostgreSQL 的索引、执行计划和锁，并使用 Psycopg 3 与 SQLAlchemy 2.0 从 Python 操作数据库。练习使用 `agent_learning` 数据库中的 `public.tasks` 等表。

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
