-- 09 分组统计
-- 连到 agent_learning，在 DBeaver 用 Command + Return 逐条执行。
-- 两条 SELECT 都只读数据，可以重复跑。结果以你的表里实际有多少任务为准。

-- 1. 按分类编号统计任务数。
-- FROM public.tasks 指定从任务表读取。category_id 是任务的分类编号。
-- GROUP 是「分组」，BY 是「按」。GROUP BY category_id 把同一个分类编号的任务分到一组。
-- 分类编号是 NULL 的行也会分到同一组，这一组表示「未分类」。
-- COUNT 是「计数」。COUNT(*) 里的 * 表示按行数来数，每个组里有几行就返回几。
-- SELECT 决定输出哪些列，每组输出一行，显示分类编号和这一组的任务数。
-- AS task_count 给计数结果起列名 task_count，意思是「任务数量」。
-- ORDER BY category_id 把结果按分类编号从小到大排，NULL 默认放在最后。
-- 按 00 到 08 各跑一次，预期分类 1 有 2 条，未分类有 2 条。
SELECT category_id, COUNT(*) AS task_count
FROM public.tasks
GROUP BY category_id
ORDER BY category_id;

-- 2. 按分类名称查看任务数，同时显示还没有任务的分类。
-- FROM 先写分类表，AS c 把分类表简称为 c。AS t 把任务表简称为 t。
-- LEFT JOIN 保留左边的每个分类。ON 表示按分类编号配对，c.id 必须等于 t.category_id。
-- 以 c.id 和 c.name 分组，每个分类只输出一行。编号不同的同名分类也会分开。
-- COUNT(t.id) 只数任务编号有值的行。分类没有任务时，联表结果里的 t.id 是 NULL，
-- 所以它的计数是 0。COUNT(*) 会把这行也计进去。
-- SELECT 显示分类名称和任务数，ORDER BY c.id 按分类编号从小到大显示。
-- 预期「SQL 基础」有 2 条，「进阶练习」有 0 条。
SELECT c.name AS category_name, COUNT(t.id) AS task_count
FROM public.task_categories AS c
LEFT JOIN public.tasks AS t
    ON c.id = t.category_id
GROUP BY c.id, c.name
ORDER BY c.id;
