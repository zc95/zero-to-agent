-- 06 排序与分页
-- 连到 agent_learning。完成 05 后，表里只剩「练习建表」。

-- 1. 补三条练习数据，这样每页放两条就能看到两页。
-- INSERT INTO 表示「插入到」。public.tasks 是目标表，(title) 表示只填写标题列。
-- VALUES 后面的每一对括号是一条新记录，三组括号用逗号隔开。
-- 英文单引号里的文字是任务标题。id 会自动生成，done 会使用默认值 false。
-- 这条 INSERT 只执行一次。重新练习时，从下面的 SELECT 开始。
INSERT INTO public.tasks (title)
VALUES ('练习排序'), ('练习分页'), ('预习联表');

-- 2. 查看第一页。
-- SELECT id, title 选出编号和标题两列，FROM public.tasks 指定从任务表读取。
-- ORDER BY id 表示先按任务编号排序。ASC 是 ascending，表示从小到大。
-- LIMIT 2 表示最多返回两行。预期看到「练习建表」和「练习排序」。
SELECT id, title
FROM public.tasks
ORDER BY id ASC
LIMIT 2;

-- 3. 查看第二页。
-- 这一页仍然读取同一张表、显示同样的两列，并沿用相同的排序规则。
-- OFFSET 2 表示在排序结果里跳过前两行，然后用 LIMIT 2 取接下来的两行。
-- 前两行的 id 是 1 和 3。OFFSET 数的是行的位置，跳过它们后会看到编号 4 和 5。
-- 预期标题是「练习分页」和「预习联表」。
SELECT id, title
FROM public.tasks
ORDER BY id ASC
LIMIT 2 OFFSET 2;
