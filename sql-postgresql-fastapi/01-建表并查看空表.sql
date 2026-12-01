-- 01 建表并查看空表
-- 连接 00 创建的 agent_learning，用 Option + X 执行整个文件一次。
-- 如果 tasks 已经建好，可以直接开始 02。

-- 创建任务表。
-- CREATE 是「创建」，TABLE 指要创建的对象是一张表。
-- public 是模式（schema），用来组织表。tasks 是表名，意思是「任务」。
-- public.tasks 中的点把模式名和表名连在一起，表示 public 里的 tasks 表。
-- 括号里定义各列。每行先写列名，再写类型和规则，各列用英文逗号隔开。
--
-- id 是任务编号，integer 表示整数，比如 1、2、3。这里用整数给任务编号。
-- GENERATED ALWAYS AS IDENTITY 连起来表示 id 由数据库自动生成。
-- GENERATED 是「生成」，ALWAYS 是「总是」，AS IDENTITY 表示把它设为自动编号列。
-- PRIMARY KEY 是「主键」，要求 id 有值且不重复，用它就能定位一条任务。
-- title 是「标题」，text 表示文本，NOT NULL 要求这一列有值。
-- NULL 表示没有值，NOT NULL 表示数据库会拒绝把这一列存成 NULL。
-- done 表示「是否完成」，boolean 表示布尔类型，有 true（真）和 false（假）两个值。
-- done 的 NOT NULL 要求每条任务都得有明确的完成状态。
-- DEFAULT false 表示插入时省略 done，数据库就填上 false，也就是「未完成」。
CREATE TABLE public.tasks (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title text NOT NULL,
    done boolean NOT NULL DEFAULT false
);

-- 查询空表。SELECT 后列出要在结果中显示的列名，多个列名用逗号隔开。
-- FROM 是「从」，后面写要读取的表。预期看到 id、title、done 三列，结果有 0 行。
SELECT id, title, done FROM public.tasks;
