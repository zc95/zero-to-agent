"""启动本机任务进度接口。按 Control + C 停止服务。"""

# 在仓库根目录运行：.venv/bin/python '12-async-streaming/04-FastAPI流式接口.py'

# uvicorn 将 FastAPI 应用暴露为本机 HTTP 服务。
import uvicorn

# app 已注册 /tasks/{task_id}/stream 路由。
from task_stream import app

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8012)
