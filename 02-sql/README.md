# SQL

SQL 是查询和修改关系型数据库的语言。本章使用 PostgreSQL 练习建表、增删改查、筛选与分页、联表、聚合、事务和索引执行计划，并用 DBeaver 执行与查看数据。

## 基本概念

- **主键** 唯一标识表中的一行，**外键** 用于关联另一张表中的记录。
- **约束** 限制数据，例如 `NOT NULL` 要求列有值。
- **联表（JOIN）** 根据关联条件组合多张表的数据，**分组聚合** 按条件分组并计算数量等结果。
- **事务** 将多条操作作为一组处理，通过 `COMMIT` 提交或 `ROLLBACK` 回滚。**保存点** 允许回滚事务中的一部分操作。
- **DBeaver** 是连接数据库、查看数据和执行 SQL 的图形客户端。

## 参考文档

- [PostgreSQL SQL 基础教程](https://www.postgresql.org/docs/18/tutorial-sql.html)
- [事务保存点](https://www.postgresql.org/docs/18/sql-savepoint.html)
- [DBeaver SQL 编辑器](https://dbeaver.com/docs/dbeaver/SQL-Editor/)
- [DBeaver 执行 SQL](https://dbeaver.com/docs/dbeaver/SQL-Execution/)
