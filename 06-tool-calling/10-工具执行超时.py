"""限制工具执行的等待时间，并处理超时。"""

# 在仓库根目录运行：.venv/bin/python '06-tool-calling/10-工具执行超时.py'
# 本例模拟异步查询，不连接数据库，也不调用模型 API。
# 流程：启动查询工具 → 等待结果 → 超时则捕获错误并返回提示。

# asyncio：Python 标准库，提供异步任务、等待和超时处理。
import asyncio

# 模拟工具查询需要 2 秒；超过下面的等待时间就会触发超时。
query_seconds = 2
# 默认最多等待 3 秒，查询会成功。改成 1 秒可以观察超时处理。
timeout_seconds = 3


# async def 定义异步函数，类似 JavaScript 中的 async function。
async def get_task_status(task_id: int) -> dict:
    print("开始查询任务：", task_id)
    # sleep() 模拟等待外部服务；await 等待这个异步操作完成，不会阻塞事件循环。
    await asyncio.sleep(query_seconds)
    return {"task_id": task_id, "done": False}


# main() 负责运行工具，并处理等待超时。
async def main() -> None:
    try:
        # wait_for() 等待异步工具，timeout 的单位是秒。
        # 若超过时间，它会取消当前这个异步任务并抛出 TimeoutError。
        result = await asyncio.wait_for(get_task_status(7), timeout=timeout_seconds)
        print("工具结果：", result)
    except TimeoutError:
        # 捕获超时后提供清楚的提示，程序不因这个异常直接终止。
        print("工具查询超时，请稍后重试。")


# asyncio.run() 启动事件循环并运行 main()，类似启动异步任务的入口。
asyncio.run(main())

# 练习结论：工具在限定时间内完成时返回结果；超时会取消等待并显示提示。
