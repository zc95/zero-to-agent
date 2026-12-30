# FastAPI

FastAPI 是用 Python 开发 HTTP 接口的框架。本章通过任务接口练习请求参数、数据校验、错误响应和数据库增删改查。

## 运行

先按 [PostgreSQL 章节](../03-postgresql/README.md#运行)准备练习库和 Python 驱动。五个脚本分别对应五个阶段，任选一个启动即可。以下命令在仓库根目录运行，启动包含完整增删改查接口的第 5 节。

```sh
.venv/bin/python -m pip install 'fastapi[standard]'
.venv/bin/fastapi dev '04-fastapi/05-删除任务.py'
```

打开[本地接口文档](http://127.0.0.1:8000/docs)，用 `POST /tasks` 创建一条测试任务，再用返回的 ID 查询、更新和删除。删除成功返回 `204`，再次查询同一 ID 返回 `404`。

## 基本概念

- **路由** 将 HTTP 方法和路径对应到处理函数，例如 `GET /tasks`。
- **路径参数** 是路径中的变量，**查询参数** 位于 URL 的 `?` 之后，**请求体** 用于传递请求数据。
- **Pydantic 模型** 用 Python 类型声明数据结构，FastAPI 使用它校验请求和描述响应。
- **响应状态码** 表示请求的处理结果，例如 `201` 表示创建成功，`404` 表示资源未找到。
- **OpenAPI** 是描述 HTTP 接口的规范。FastAPI 根据接口声明生成文档，可通过 `/docs` 查看和试用。

## 参考文档

- [FastAPI 教程](https://fastapi.tiangolo.com/zh/tutorial/)
- [路径参数](https://fastapi.tiangolo.com/zh/tutorial/path-params/)
- [查询参数](https://fastapi.tiangolo.com/zh/tutorial/query-params/)
- [请求体](https://fastapi.tiangolo.com/zh/tutorial/body/)
- [响应模型](https://fastapi.tiangolo.com/zh/tutorial/response-model/)
- [SQL 关系型数据库](https://fastapi.tiangolo.com/zh/tutorial/sql-databases/)
- [Pydantic 模型](https://docs.pydantic.dev/latest/concepts/models/)
