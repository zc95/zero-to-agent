"""注入一次写入故障，用独立查询给执行结果评分。"""

# closing 保证每个样例使用全新的数据库。
from contextlib import closing

# complete_task 在非故障轮执行正常写入。
# open_tasks 创建内存数据库。
# query_task 从外部检查最终状态。
# run_agent 执行同一套循环。
from harness import complete_task, open_tasks, query_task, run_agent


def evaluate(decide, verify=True, *, scenario="正常写入"):
    if scenario not in ("正常写入", "首次误报", "提交前超时", "提交后超时"):
        raise ValueError("未知测试场景")
    attempts = 0

    def write(db, task_id):
        # nonlocal 让内部函数修改外层的计数，下一次调用仍能看到它。
        nonlocal attempts
        attempts += 1
        if attempts == 1 and scenario == "提交前超时":
            raise TimeoutError
        if attempts == 1 and scenario == "提交后超时":
            complete_task(db, task_id)
            raise TimeoutError
        if attempts == 1 and scenario == "首次误报":
            # 模拟工具误报更新 1 行，实际没有提交任何写入。
            return 1
        return complete_task(db, task_id)

    with closing(open_tasks()) as db:
        result = run_agent(db, decide, can_write=True, verify=verify, write=write)
        # 评分器独立回读，避免用 Agent 自己的成功标记给自己打分。
        done = query_task(db, 7)["done"]
        result["passed"] = result["success"] and done
        result["false_success"] = result["success"] and not done
        result["attempts"] = attempts
        return result
