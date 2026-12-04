-- 04 更新任务
-- 完成 02 插入任务后，在 agent_learning 里用 Option + X 执行本文件。

-- 1. 把编号为 1 的任务标记为完成。
-- UPDATE 是「更新」，public.tasks 是要修改的表。
-- SET 是「设为」。SET 后面的等号表示写入新值，把 done（是否完成）设成 true（已完成）。
-- WHERE 后面写要更新哪些行。id = 1 在这里表示筛出编号等于 1 的那一行。
-- id 是主键，每个编号只能出现一次，因此最多会匹配一行。
-- 预期更新 1 行。省略 WHERE 时，表里的每一行都会被更新。
UPDATE public.tasks
SET done = true
WHERE id = 1;

-- 2. 查一下更新后的表。
-- SELECT 指定要显示的列，FROM 指定从哪张表读取，ORDER BY id 按编号升序排列。
-- 预期仍有两条任务，编号 1 的 done 已改为 true，编号 2 的 done 原本就是 true。
SELECT id, title, done
FROM public.tasks
ORDER BY id;

-- 3. 再查待办任务。
-- false 表示「未完成」。WHERE done = false 只保留未完成的行，SELECT title 只显示标题。
-- 两条任务都已完成，所以结果有 0 行。
SELECT title
FROM public.tasks
WHERE done = false;
