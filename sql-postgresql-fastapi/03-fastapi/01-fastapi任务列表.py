"""用 FastAPI 写第一个 GET /tasks 接口，返回两条练习任务。"""

# 在仓库根目录的终端安装一次。-m pip 用项目虚拟环境的 Python 运行 pip。
# [standard] 会一起安装 fastapi 命令和它启动开发服务器所需的依赖。
# python/.venv/bin/python -m pip install 'fastapi[standard]'

# 在仓库根目录启动服务。dev 是开发模式，修改代码后服务会自动重新加载。
# python/.venv/bin/fastapi dev "sql-postgresql-fastapi/03-fastapi/01-fastapi任务列表.py"
# 服务启动后，用浏览器打开 http://127.0.0.1:8000/tasks 查看 JSON。
# 127.0.0.1 代表本机，8000 是端口，/tasks 是请求路径。
# 也可以打开 http://127.0.0.1:8000/docs，用 Try it out → Execute 发送请求。
# 学完后回终端按 Control + C 停止服务器。

from fastapi import FastAPI

# FastAPI() 创建应用对象。app 是注册路由的地方，开发服务器会加载它。
app = FastAPI()


# @app.get(...) 是路由装饰器，把下面的函数登记给指定的 HTTP 请求。
# get 表示读取数据，/tasks 是请求路径。浏览器访问这个地址时会发出 GET 请求。
# 如果写过 NestJS，可以把它类比成控制器里的 @Get("tasks")。
@app.get("/tasks")
def list_tasks():
    # return 把数据交回 FastAPI。这里返回一个列表，每个字典代表一条任务。
    # FastAPI 会把列表和字典转换成 JSON，Python 的 False / True 会变成 false / true。
    # 预期返回 HTTP 200 和两条任务。这里直接用固定数据，方便先看清路由和响应。
    return [
        {"id": 1, "title": "练习建表", "done": True},
        {"id": 2, "title": "学习 FastAPI", "done": False},
    ]
