"""同样三次查询，比较逐个等待和并发等待。"""

# 在仓库根目录运行：.venv/bin/python '12-async-streaming/01-协程与并发.py'

# asyncio 提供事件循环、协程调度和异步等待。
import asyncio
# perf_counter 记录实际经过的时间。
from time import perf_counter


async def query(task_id):
    print("开始查询", task_id)
    # 模拟等待网络响应。等待时事件循环可以运行别的协程。
    await asyncio.sleep(0.05)
    return f"任务 {task_id}"


async def main():
    ids = [7, 8, 9]
    start = perf_counter()
    serial = [await query(number) for number in ids]
    print("串行结果", serial, "耗时", round(perf_counter() - start, 3))

    # 调用 async def 得到协程对象。gather 调度它们，按传入顺序返回结果。
    start = perf_counter()
    jobs = [query(number) for number in ids]
    parallel = await asyncio.gather(*jobs)
    print("并发结果", parallel, "耗时", round(perf_counter() - start, 3))
    assert serial == parallel


asyncio.run(main())
