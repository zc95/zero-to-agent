"""通过 FastAPI 测试客户端验证事件内容和顺序。无需提前启动服务。"""

# 在仓库根目录运行：.venv/bin/python '12-async-streaming/05-检查流式事件.py'

# json 解析每条事件的数据。
import json

# TestClient 在进程内调用 FastAPI 路由。
from fastapi.testclient import TestClient

# app 与第 4 节共用同一个应用。
from task_stream import app

with TestClient(app) as client:
    for number, expected in [(7, ["progress", "delta", "delta", "done"]), (99, ["progress", "failed"])]:
        response = client.get(f"/tasks/{number}/stream")
        assert response.headers["content-type"].startswith("text/event-stream")
        names = []
        for frame in response.text.rstrip().split("\n\n"):
            event, data = frame.splitlines()
            names.append(event.removeprefix("event: "))
            print(names[-1], json.loads(data.removeprefix("data: ")))
        assert names == expected
    # 路径参数校验发生在响应开始之前。
    assert client.get("/tasks/abc/stream").status_code == 422
