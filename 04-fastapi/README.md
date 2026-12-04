# FastAPI

FastAPI 是用 Python 写 HTTP 接口的框架。任务接口通过 SQLAlchemy 读写 PostgreSQL，并把查询结果和新增的任务以 JSON 返回。

- **路由**把请求方法和路径对应到 Python 函数。例如 `@app.get("/tasks")` 会把 `GET /tasks` 注册给下面的函数。
- **路径参数**可以传任务编号，查询参数可以传筛选条件，请求体可以传待新增的任务数据。
- **响应**可以直接返回 Python 列表和字典，FastAPI 会转换为 JSON。
- `fastapi dev` 启动本地开发服务。打开 `/docs` 可以查看和试跑应用里的接口。

## 路径参数与查询参数

- `GET /tasks/{task_id}` 从 URL 的路径读取任务编号。`Path(ge=1)` 可以限制编号至少为 `1`，参数不符合声明时返回 `422`。
- `GET /tasks?done=false` 从问号后读取完成状态。`Query(description=...)` 提供文档说明，`bool | None` 加 `= None` 让该筛选项可以省略。
- 按编号找不到任务时，本例用 `HTTPException` 返回 `404`，并用 `responses` 在 Swagger 中声明错误结构。列表没有匹配项时仍返回 `200` 和空数组 `[]`。

## 请求体与响应模型

- Pydantic 的 `BaseModel` 定义 JSON 结构。用类型标注声明字段类型，用 `Field()` 设置长度限制、字段说明和示例。
- `Body(description=...)` 描述整个请求体。提交的 JSON 不符合请求模型时，FastAPI 默认返回 `422`。
- `response_model` 声明返回结构。`list[TaskResponse]` 表示返回一个任务列表，`TaskResponse` 表示返回一条任务。
- `status_code` 指定成功状态码，例如 `201` 表示创建成功。`tags`、`summary`、`description` 和 `response_description` 分别定义文档分组、接口标题、详细说明和成功响应说明。

## 读取数据库

- 应用共用一个 `Engine`。每次请求用 `with Session(engine) as session:` 建立自己的会话，查询完成后关闭。
- `select(Task).order_by(Task.id)` 按任务编号读取记录。`session.scalars(statement).all()` 把查询结果收成 ORM 对象列表。
- SQLAlchemy 的 `Task` 描述表的映射，Pydantic 的 `TaskResponse` 描述 JSON 响应。`ConfigDict(from_attributes=True)` 允许 `TaskResponse.model_validate(task)` 从 ORM 对象的属性取值。

## 写入数据库

- `POST /tasks` 先按请求模型校验标题，再创建 `Task` 对象。`session.add(task)` 登记新增，`session.commit()` 把写入提交到数据库。
- `session.refresh(task)` 会主动重读这条记录。接口可以用响应模型返回数据库生成的编号和已保存的字段。
- `PATCH /tasks/{task_id}` 用路径参数定位任务，用请求体传新的完成状态。修改 ORM 对象的 `done` 属性后调用 `session.commit()` 保存，成功时返回 `200` 和更新后的任务。
- `DELETE /tasks/{task_id}` 按编号查到任务后，用 `session.delete(task)` 登记删除，再用 `session.commit()` 提交。成功时返回 `204`，响应体为空；再次查询该编号会得到 `404`。

**官方文档**

- [FastAPI 教程（官方中文）](https://fastapi.tiangolo.com/zh/tutorial/)
- [第一个接口与交互式文档（官方中文）](https://fastapi.tiangolo.com/zh/tutorial/first-steps/)
- [路径参数和数值校验（官方中文）](https://fastapi.tiangolo.com/zh/tutorial/path-params-numeric-validations/)
- [查询参数（官方中文）](https://fastapi.tiangolo.com/zh/tutorial/query-params/)
- [附加响应和 OpenAPI（官方中文）](https://fastapi.tiangolo.com/zh/advanced/additional-responses/)
- [请求体（官方中文）](https://fastapi.tiangolo.com/zh/tutorial/body/)
- [用 PATCH 进行部分更新（官方中文）](https://fastapi.tiangolo.com/zh/tutorial/body-updates/#patch)
- [响应模型（官方中文）](https://fastapi.tiangolo.com/zh/tutorial/response-model/)
- [Pydantic 模型与对象属性读取（官方英文）](https://pydantic.dev/docs/validation/latest/concepts/models/#arbitrary-class-instances)
- [接口标签、描述与状态码（官方中文）](https://fastapi.tiangolo.com/zh/tutorial/path-operation-configuration/)
- [响应状态码（官方中文）](https://fastapi.tiangolo.com/zh/tutorial/response-status-code/)
- [SQL 关系型数据库（官方中文）](https://fastapi.tiangolo.com/zh/tutorial/sql-databases/)
