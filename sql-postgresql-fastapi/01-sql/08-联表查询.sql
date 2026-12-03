-- 08 联表查询
-- 连到 agent_learning，先完成 07。用 Command + Return 逐条执行，比较两个结果。
-- tasks 是任务表，category_id 存分类编号。task_categories 是分类表，id 是分类自己的编号。
-- 比如「练习建表」的 category_id 是 1，分类表里 id 为 1 的名称是「SQL 基础」。

-- 1. 用 INNER JOIN 查出已经匹配到分类的任务。
-- JOIN 是「连接两张表」，INNER 是「内」，INNER JOIN 只返回两边都匹配成功的行。
-- FROM 指定第一张表。public 是模式名，tasks 是表名，中间的点表示「public 里的 tasks 表」。
-- AS 表示「起别名」。AS t 把任务表简称为 t，AS c 把分类表简称为 c。
-- t 和 c 是这条查询里临时起的名字，分别取自 task（任务）和 category（分类）的首字母。
-- ON 后面写匹配条件。等号表示任务的分类编号必须等于分类表里的编号。
-- t.category_id 指任务表中的分类编号，c.id 指分类表中的编号。点前写表别名，点后写列名。
-- SELECT 后用逗号列出要显示的列。t.id 是任务编号，t.title 是任务标题，c.name 是分类名称。
-- c.name AS category_name 把结果里的列头显示为 category_name（分类名称）。
-- ORDER BY t.id 按任务编号从小到大排序，分号结束这条查询。
-- 预期有两行，任务 1 和 3 的分类名称都是「SQL 基础」。
SELECT t.id, t.title, c.name AS category_name
FROM public.tasks AS t
INNER JOIN public.task_categories AS c
    ON t.category_id = c.id
ORDER BY t.id;

-- 2. 用 LEFT JOIN 查询全部任务，包括还没分类的。
-- LEFT 是「左边」，左表就是 FROM 后面先写的任务表。LEFT JOIN 会保留左表的每一行。
-- ON 仍然按分类编号匹配。有匹配就取出分类名称，找不到时右表的分类名称显示 NULL。
-- NULL 表示缺少值。这里表示这条任务还没有分类。
-- 预期有四行，任务 1 和 3 显示「SQL 基础」，任务 4 和 5 的分类名称是 NULL。
SELECT t.id, t.title, c.name AS category_name
FROM public.tasks AS t
LEFT JOIN public.task_categories AS c
    ON t.category_id = c.id
ORDER BY t.id;
