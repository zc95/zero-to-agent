-- 07 任务分类与外键
-- 连到 agent_learning，完成 06 后第一次按顺序执行。建表和加列只做一次。

-- 1. 创建分类表，每个分类有一个唯一编号和一个名称。
-- CREATE 是「创建」，TABLE 是「表」。public 是用来组织表的模式（schema）。
-- task_categories 是表名，task 是「任务」，categories 是「分类」的复数。
-- public.task_categories 中的点把模式和表名连起来。括号里定义各列，逗号分隔列，分号结束语句。
-- id 是分类编号，integer 是整数类型，这里要存的是 1、2 这样的编号。
-- GENERATED 是「生成」，ALWAYS 是「总是」，AS IDENTITY 表示把 id 设成自动编号列。
-- GENERATED ALWAYS AS IDENTITY 连起来表示，普通插入时由数据库自动为分类生成编号。
-- PRIMARY KEY 是「主键」，保证 id 有值且不重复，可以用它找出一个确定的分类。
-- name 是分类名称，text 是文本类型。NULL 表示缺少值，NOT NULL 要求名称有值。
CREATE TABLE public.task_categories (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name text NOT NULL
);

-- INSERT INTO 表示「插入到」，(name) 指定只填写分类名称这一列。
-- VALUES 后面是要插入的值，每对括号是一行。英文单引号里的文字是分类名称。
-- 这里省略了 id，数据库会自动给两条分类分配编号。
INSERT INTO public.task_categories (name)
VALUES ('SQL 基础'), ('进阶练习');

-- SELECT 选出 id、name 两列，FROM 指定从分类表读取，ORDER BY id 按编号升序显示。
-- 预期编号 1 对应「SQL 基础」，编号 2 对应「进阶练习」。
SELECT id, name
FROM public.task_categories
ORDER BY id;

-- 2. 给已有的任务表加一列，用它记录分类的编号。
-- ALTER 是「修改」，ALTER TABLE public.tasks 表示修改已有的任务表。
-- ADD 是「添加」，COLUMN 是「列」，ADD COLUMN 表示给表新增一列。
-- category_id 是列名，category 是「分类」，id 是「编号」。
-- integer 表示分类编号是整数，和分类表的 id 类型相同。
-- REFERENCES 表示「引用」。public.task_categories(id) 指分类表里的 id 列。
-- 外键是引用另一张表的列。填 category_id = 1，就要求分类表里有 id = 1。
-- 新列允许 NULL。刚加完这一列时，每条已有任务的分类值都是 NULL，表示还没分类。
ALTER TABLE public.tasks
ADD COLUMN category_id integer REFERENCES public.task_categories(id);

-- 3. 把编号为 1 和 3 的两条任务都归到编号为 1 的「SQL 基础」。
-- ALTER TABLE 修改表结构，比如新增一列。UPDATE 修改已有记录里某一列的值。
-- UPDATE 指定要修改的表。SET category_id = 1 把任务的分类编号写成 1。
-- WHERE id = 1 选中的是任务编号为 1 的那一行。两个 1 分别属于分类表和任务表。
UPDATE public.tasks
SET category_id = 1
WHERE id = 1;

-- 第二条 WHERE id = 3 选中任务 3，SET 仍填分类编号 1。两条任务可以属于同一个分类。
UPDATE public.tasks
SET category_id = 1
WHERE id = 3;

-- title 是任务标题。SELECT 选出任务编号、任务标题和分类编号，ORDER BY id 按任务编号升序显示。
-- 预期任务 1 和 3 的 category_id 是 1，任务 4 和 5 的 category_id 是 NULL。
SELECT id, title, category_id
FROM public.tasks
ORDER BY id;

-- 想亲眼看外键怎么检查数据，可以在自动提交模式下单独运行下面这条语句。
-- 分类表里没有编号 999，PostgreSQL 会报外键约束错误，任务 1 的分类仍是 1。
-- UPDATE public.tasks SET category_id = 999 WHERE id = 1;
