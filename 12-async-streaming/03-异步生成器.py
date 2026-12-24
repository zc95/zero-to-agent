"""逐段拼接结果，再模拟用户中途停止。"""

# 在仓库根目录运行：.venv/bin/python '12-async-streaming/03-异步生成器.py'

# asyncio 启动事件循环。
import asyncio
# aclosing 在提前跳出循环时显式关闭异步生成器。
from contextlib import aclosing

# progress 产生事件名和对应数据。
from task_stream import progress


async def main():
    answer = ""
    async for name, data in progress(7):
        if name == "delta":
            answer += data["text"]
        print(name, data, "当前回答", answer)
    assert answer == "任务标题为学习 LangGraph"

    async with aclosing(progress(8)) as source:
        async for name, data in source:
            print("收到首条进度后停止", data)
            break


asyncio.run(main())
