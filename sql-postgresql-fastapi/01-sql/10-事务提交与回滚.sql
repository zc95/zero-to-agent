-- 10 事务提交与回滚
-- 连到 agent_learning，在同一个 SQL 编辑器里用 Command + Return 逐条执行。
-- 保持 DBeaver 顶部显示 Auto，用下面的 SQL 显式开启和结束事务。
-- 事务把多个操作放在一起。结束时，可以提交这组修改，也可以把这组修改撤销。

-- 1. 先记录修改前的状态。
-- SELECT 选出 id（编号）、title（标题）、done（是否完成）三列。
-- FROM public.tasks 表示从 public 模式里的任务表读取。
-- WHERE 是筛选条件。id IN (4, 5) 表示保留编号是 4 或 5 的行。
-- ORDER BY id 按编号从小到大排序。首次练习时，这两条任务的 done 都是 false。
SELECT id, title, done
FROM public.tasks
WHERE id IN (4, 5)
ORDER BY id;

-- 2. 开启事务，做两次修改。
-- BEGIN 是「开始」。分号结束这条命令，后面的操作进入这个事务。
BEGIN;

-- UPDATE 指定要改哪张表。SET done = true 把完成状态设为真。
-- WHERE id = 4 在这里选中编号为 4 的任务。第二条语句用同样的方式修改编号 5。
UPDATE public.tasks
SET done = true
WHERE id = 4;

UPDATE public.tasks
SET done = true
WHERE id = 5;

-- 在当前事务里查看修改，两条任务的 done 都是 true，此时还没提交。
SELECT id, title, done
FROM public.tasks
WHERE id IN (4, 5)
ORDER BY id;

-- 3. 回滚，再查一次。
-- ROLLBACK 是「回滚」，会撤销从 BEGIN 开始的两次修改，并结束这个事务。
ROLLBACK;

-- 两条任务回到修改前的状态。首次练习时，done 应该都恢复成 false。
SELECT id, title, done
FROM public.tasks
WHERE id IN (4, 5)
ORDER BY id;

-- 4. 开启一个新事务，重复同样的两次修改。
BEGIN;

UPDATE public.tasks
SET done = true
WHERE id = 4;

UPDATE public.tasks
SET done = true
WHERE id = 5;

-- COMMIT 是「提交」。两次修改一起保存，这个事务随之结束。
COMMIT;

-- 提交后再查询，两条任务的 done 仍然是 true。
SELECT id, title, done
FROM public.tasks
WHERE id IN (4, 5)
ORDER BY id;
