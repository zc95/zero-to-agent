-- 03 筛选任务
-- 在 agent_learning 里跑完 02 后，先把光标放进第 1 条 SELECT，按 Command + Return。
-- 看完待办结果，再把光标放进第 2 条 SELECT，按同一个快捷键查看已完成的任务。
-- Option + X 会按顺序执行整个文件，依次运行下面两条查询。
-- 这里的 SELECT 只查询数据。本文件的预期结果对应 02 刚插入的数据。

-- 1. 查待办任务。
-- SELECT title 表示结果只显示标题列。FROM public.tasks 表示从 public 模式里的任务表读取。
-- WHERE 后面写筛选条件。等号 = 在这里是「是否等于」。
-- done 表示是否完成，false 表示「未完成」。WHERE done = false 只保留待办任务。
-- ORDER BY id 按任务编号从小到大排序。预期标题是「练习建表」。
SELECT title
FROM public.tasks
WHERE done = false
ORDER BY id;

-- 2. 查已完成的任务。
-- true 表示「已完成」，所以 WHERE done = true 只保留已完成的任务。
-- 这次也只查询标题，并按任务编号排序。预期标题是「复习 Python」。
SELECT title
FROM public.tasks
WHERE done = true
ORDER BY id;
