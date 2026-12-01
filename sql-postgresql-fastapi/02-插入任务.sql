-- 02 插入任务
-- 确认连到 agent_learning，并且 01 创建的 tasks 还是空表。
-- 用 Option + X 执行整个文件一次。再次执行会多插入两条任务。

-- 加入一条待办任务和一条已完成任务。
-- INSERT INTO 表示「插入到」，后面先写表名，再在括号里写本次要填写的列。
-- public.tasks 表示 public 模式里的 tasks 表。title 是标题，done 表示是否完成。
-- VALUES 表示「要写入的值」。右边括号中的值和左边的列名按位置一一对应。
-- 用英文单引号围住文本，比如 '练习建表'。布尔值 true 和 false 直接写。
-- 第一条把「练习建表」写进 title。省略了 done，所以用默认值 false。
-- 第二条左边的 (title, done) 有两列。右边第一个值给 title，第二个值 true 给 done。
-- 两条语句都省略了 id，编号由数据库生成。
INSERT INTO public.tasks (title) VALUES ('练习建表');
INSERT INTO public.tasks (title, done) VALUES ('复习 Python', true);

-- 查出刚插入的两条任务。
-- SELECT 选出要显示的列，FROM 指定从哪张表查。
-- id 是任务编号。SELECT 后写的列顺序，就是结果从左到右显示的顺序。
-- ORDER BY 是「按……排序」，id 是用来排序的列。默认升序，编号小的排在前面。
-- 预期结果
-- 1 | 练习建表    | false
-- 2 | 复习 Python | true
SELECT id, title, done
FROM public.tasks
ORDER BY id;
