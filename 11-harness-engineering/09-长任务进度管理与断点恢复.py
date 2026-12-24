"""让两个独立的 Python 进程分别执行查询和恢复写入。"""

# 在仓库根目录运行：.venv/bin/python '11-harness-engineering/09-长任务进度管理与断点恢复.py'

# subprocess 启动新的 Python 进程。
import subprocess
# sys 获取当前解释器路径和命令行参数。
import sys
# closing 关闭连接。
from contextlib import closing
# Path 拼接临时数据库路径。
from pathlib import Path
# TemporaryDirectory 在两个子进程结束后清理练习数据。
from tempfile import TemporaryDirectory

# offline 使用固定决策逻辑。
from decisions import offline
# complete_task 演示重复请求。
# open_tasks 打开同一份磁盘数据。
# run_agent 从检查点恢复轮次、预算和反馈。
from harness import complete_task, open_tasks, run_agent

if len(sys.argv) == 1:
    with TemporaryDirectory() as directory:
        path = Path(directory) / "tasks.sqlite"
        for stage in ("start", "resume"):
            # check=True 让子进程失败时父进程也停止。
            subprocess.run([sys.executable, __file__, stage, str(path)], check=True)
else:
    stage, path = sys.argv[1:]
    with closing(open_tasks(path)) as db:
        # run_id 标识同一次任务。can_write 在恢复时重新传入。
        result = run_agent(db, offline, can_write=True, run_id="lesson-7",
                           pause_after_query=stage == "start")
        print(stage, result["reason"], "累计轮次：", result["rounds"])
        print("本进程事件：", result["trace"])
        if stage == "start":
            assert result["reason"] == "已暂停"
        else:
            assert result["success"] and result["rounds"] == 2
            print("重复提交更新行数：", complete_task(db, 7))
