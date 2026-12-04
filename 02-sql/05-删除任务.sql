-- 05 删除任务
-- 在 agent_learning 里完成 04 后，第一次练习用 Command + Return 逐条执行。

-- 1. 先确认要删哪一行。
-- SELECT 后写要看的列，id 是编号，title 是标题，done 是完成状态。
-- FROM public.tasks 表示从 public 模式里的 tasks 表读取。
-- WHERE 是筛选条件，等号表示「是否等于」，所以这里只返回编号等于 2 的行。
-- 预期看到编号 2 的任务「复习 Python」。确认结果后再执行下一条。
SELECT id, title, done
FROM public.tasks
WHERE id = 2;

-- 2. 删除刚才查到的任务。
-- DELETE 是「删除」，FROM 后面写要从哪张表删除。
-- DELETE FROM public.tasks 操作的是表里的数据行，删完之后表和列还在。
-- WHERE id = 2 限定删除范围。id 是主键，因此这个条件最多匹配一行。
-- 省略 WHERE 会删掉表里的所有行。预期这条语句只删除 1 行。
DELETE FROM public.tasks
WHERE id = 2;

-- 3. 查剩下的任务。预期只看到编号 1 的「练习建表」。
-- ORDER BY id 把返回的结果按编号从小到大排序。
SELECT id, title, done
FROM public.tasks
ORDER BY id;
