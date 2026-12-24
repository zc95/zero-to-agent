"""限制同时执行的查询数量，比较正常完成和整组超时。"""

# 在仓库根目录运行：.venv/bin/python '12-async-streaming/02-并发限制与取消.py'

# asyncio 提供信号量、任务组和超时控制。
import asyncio


async def batch(seconds):
    # 同时最多有两个查询占用连接。
    slots = asyncio.Semaphore(2)
    finished = []

    async def query(number):
        async with slots:
            print("占用连接", number)
            try:
                await asyncio.sleep(0.05)
                finished.append(number)
            finally:
                # 任务被取消也要清理资源，退出 async with 时归还名额。
                print("释放连接", number)

    try:
        # 超时覆盖排队和实际执行。TaskGroup 会等待被取消的子任务清理完毕。
        async with asyncio.timeout(seconds):
            async with asyncio.TaskGroup() as group:
                for number in range(7, 11):
                    group.create_task(query(number))
    except TimeoutError:
        print("整组超时，已取消未完成的任务")
    print("已完成", finished)
    return finished


async def main():
    completed = await batch(1)
    cancelled = await batch(0.01)
    assert len(completed) == 4 and not cancelled


asyncio.run(main())
