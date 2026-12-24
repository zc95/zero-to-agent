# 异步编程与流式输出

查询任务时，页面可以先显示进度，再逐段显示回答。这里用固定文本模拟模型增量，重点观察协程调度、取消和 HTTP 事件传输。

## 练习

1. [协程与并发](01-协程与并发.py) 对比逐个等待和并发等待。Python 的协程对象需要调度后才开始执行。
2. [并发限制与取消](02-并发限制与取消.py) 用信号量限制并发，超时时检查连接是否归还。
3. [异步生成器](03-异步生成器.py) 用 `async for` 拼接增量，提前停止时主动关闭生成器。
4. [FastAPI 流式接口](04-FastAPI流式接口.py) 从 [task_stream.py](task_stream.py) 跟踪一次 yield 如何变成 SSE 事件。
5. [检查流式事件](05-检查流式事件.py) 验证成功、任务不存在和错误参数。测试客户端检查完整响应，实际分段到达可用下面的命令观察。

## 运行

在仓库根目录执行。第 1、2 节只需要 Python 3.13，后面沿用 FastAPI 环境。

```bash
.venv/bin/python -m pip install fastapi uvicorn httpx
.venv/bin/python '12-async-streaming/04-FastAPI流式接口.py'
```

另开终端运行 `curl -N http://127.0.0.1:8012/tasks/7/stream`。把 7 换成 99 观察失败事件。

## 前端接收

在同源页面运行。这里使用自定义事件名，结束后关闭连接，避免浏览器自动重连。

```js
const stream = new EventSource('/tasks/7/stream')
let answer = ''
stream.addEventListener('progress', e => console.log(JSON.parse(e.data).stage))
stream.addEventListener('delta', e => {
  answer += JSON.parse(e.data).text
  console.log(answer)
})
stream.addEventListener('done', () => stream.close())
stream.addEventListener('failed', e => {
  console.error(JSON.parse(e.data).message)
  stream.close()
})
stream.onerror = () => stream.close()
```

练习时可以把第 1 节的异步等待换成阻塞调用，观察并发耗时。同步阻塞 I/O 可用 `asyncio.to_thread` 转到线程执行。取消等待并不保证线程里的操作也停止。
