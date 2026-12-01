-- 00 创建练习库
-- 在 DBeaver 中连接 PostgreSQL 自带的 postgres 数据库，保持顶部的 Auto（自动提交）。
-- postgres 是安装 PostgreSQL 后已有的数据库名，可以先连进去执行建库命令。
-- 自动提交表示一条语句执行成功后，数据库立即确认保存它的改动。
-- 在 Mac 上可用 Option + X 执行整个文件，脚本提交方式需为「每条语句后（自动提交）」。
-- CREATE DATABASE 必须在事务之外运行。也可以用 Command + Return 逐条执行。
-- 事务是把操作放在一起处理的一组操作。建库时，把这条命令单独交给数据库执行。
-- 以 -- 开头的整行是注释，数据库会跳过它。
-- 英文分号 ; 表示一条 SQL 到这里结束。

-- 1. 确认当前连接的是哪个数据库。
-- SELECT 表示查询。这里直接查询一个函数的返回值。
-- current 是「当前」，database 是「数据库」。
-- current_database() 是 PostgreSQL 自带的函数，返回当前连接的数据库名。
-- 空括号 () 表示调用这个函数时不用传参数。首次执行预期看到 postgres。
SELECT current_database();

-- 2. 创建练习库。
-- CREATE 是「创建」，DATABASE 指要创建的对象是一个数据库。
-- agent_learning 是给练习库取的名字，下划线把 agent 和 learning 连起来。
-- agent 是「智能体」，learning 是「学习」，这里用这个名字表示智能体开发的练习库。
-- 这条语句只需执行一次。再次执行会提示同名数据库已经存在。
CREATE DATABASE agent_learning;

-- 建好的库可以连接了。把 DBeaver 连接设置中的「数据库」改为 agent_learning，再重新连接。
-- 新开 SQL 编辑器，再运行上面的 SELECT。看到 agent_learning 后开始 01。
