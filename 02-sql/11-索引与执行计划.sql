-- 11 索引与执行计划
-- 在 DBeaver 中连到 agent_learning，在同一个编辑器标签页里按 Command + Return 逐条执行。

-- 1. 创建临时表，生成 20,000 行演示数据。
-- TEMP 表示临时表，断开连接后会自动删除。AS SELECT 把查询结果存入新表。
-- generate_series(1, 20000) 生成连续编号，AS id 把这一列命名为 id。
CREATE TEMP TABLE index_demo_tasks AS
SELECT generate_series(1, 20000) AS id, '演示任务' AS title;

-- 2. 用 ANALYZE 收集表的统计信息，让数据库估计查询会匹配多少行。
-- pg_temp 指当前连接的临时模式。
ANALYZE pg_temp.index_demo_tasks;

-- 3. 用 EXPLAIN 看数据库打算怎么查编号 15000。
-- 预计看到 Seq Scan，表示顺序扫描表，逐行检查编号。
EXPLAIN
SELECT id, title FROM pg_temp.index_demo_tasks WHERE id = 15000;

-- 4. 给 id 列建索引，方便根据编号定位记录。
-- CREATE INDEX 后面是索引名，ON 后面写表名和要建索引的列。
CREATE INDEX index_demo_tasks_id_idx ON pg_temp.index_demo_tasks (id);

-- 5. 再看同一条查询的计划。
-- 看到 Index Scan 或 Bitmap Index Scan，且后面出现刚建的索引名，就说明用到了它。
EXPLAIN
SELECT id, title FROM pg_temp.index_demo_tasks WHERE id = 15000;

-- 想重跑时去掉下一行开头的 --，执行它来删除临时表和索引，再回到第 1 步。
-- DROP TABLE IF EXISTS pg_temp.index_demo_tasks;
