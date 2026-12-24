"""异步生成器逐条产生任务进度，FastAPI 将每条进度编码成 SSE。"""

# asyncio 模拟查询耗时。
import asyncio
# json 把换行等特殊字符编码到一行数据中。
import json

# FastAPI 创建 HTTP 服务。
from fastapi import FastAPI
# StreamingResponse 逐段发送异步生成器产出的内容。
from fastapi.responses import StreamingResponse

app = FastAPI()
tasks = {7: "学习 LangGraph", 8: "练习 MCP"}


async def progress(task_id):
    # yield 交出当前结果。调用者下次请求数据时从这里继续。
    try:
        yield "progress", {"task_id": task_id, "stage": "正在查询"}
        await asyncio.sleep(0.1)
        if task_id not in tasks:
            yield "failed", {"message": "任务不存在"}
            return
        for part in ("任务标题为", tasks[task_id]):
            yield "delta", {"text": part}
            await asyncio.sleep(0.05)
        yield "done", {"task_id": task_id}
    finally:
        print("结束本次查询", task_id)


async def events(task_id):
    async for name, data in progress(task_id):
        # event 指定事件名，data 保存负载，空行表示一条事件结束。
        payload = json.dumps(data, ensure_ascii=False)
        yield f"event: {name}\ndata: {payload}\n\n"


@app.get("/tasks/{task_id}/stream")
async def stream(task_id: int):
    # HTTP 响应开始后，用 failed 事件向前端报告业务失败。
    return StreamingResponse(events(task_id), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache"})
