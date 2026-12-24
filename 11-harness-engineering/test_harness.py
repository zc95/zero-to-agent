"""验证工具故障、权限变化、历史取舍和恢复边界。"""

# 在仓库根目录运行：.venv/bin/python -m unittest discover -s 11-harness-engineering -v

# unittest 使用标准库组织自动化测试。
import unittest
# patch 在指定范围内替换数据库读取操作。
from unittest.mock import patch

# offline 根据当前任务提出下一步操作。
from decisions import offline
# evaluate 模拟写入前后发生的超时。
from evaluation import evaluate
# build_context 构造受字符预算约束的消息。
# open_tasks 创建独立的测试数据库。
# query_task 用于检查实际业务结果。
# run_agent 执行任务。
from harness import build_context, open_tasks, query_task, run_agent


class HarnessTests(unittest.TestCase):
    def setUp(self):
        self.db = open_tasks()
        self.addCleanup(self.db.close)

    def test_timeout_before_commit(self):
        result = evaluate(offline, scenario="提交前超时")
        self.assertTrue(result["passed"])
        self.assertEqual(result["attempts"], 2)

    def test_timeout_after_commit(self):
        result = evaluate(offline, scenario="提交后超时")
        self.assertTrue(result["passed"])
        self.assertEqual(result["attempts"], 1)

    def test_unknown_failure(self):
        def broken_write(db, task_id):
            raise RuntimeError("不应记录的原始异常信息")

        result = run_agent(self.db, offline, can_write=True, write=broken_write)
        self.assertEqual(result["reason"], "写入失败")
        self.assertNotIn("原始异常信息", str(result))
        self.assertEqual(result["calls"], 2)

    def test_read_failure(self):
        with patch("harness.query_task", side_effect=TimeoutError):
            result = run_agent(self.db, offline, can_write=True)
        self.assertEqual(result["reason"], "数据库读取失败")
        self.assertFalse(query_task(self.db, 7)["done"])

    def test_revoke_on_resume(self):
        run_agent(self.db, offline, run_id="test", can_write=True, pause_after_query=True)
        result = run_agent(self.db, offline, run_id="test", can_write=False)
        self.assertEqual(result["rounds"], 1)
        self.assertEqual(result["reason"], "没有写入权限")
        self.assertFalse(query_task(self.db, 7)["done"])

    def test_read_only(self):
        result = run_agent(self.db, offline, can_write=False)
        self.assertEqual(result["rounds"], 1)
        self.assertNotIn("请调用 complete_task", str(result))

    def test_scope_on_resume(self):
        run_agent(self.db, offline, run_id="test", can_write=True, pause_after_query=True)
        with self.assertRaises(ValueError):
            run_agent(self.db, offline, task_id=8, run_id="test")

    def test_context_budget(self):
        result = run_agent(self.db, offline, char_limit=10)
        self.assertEqual(result["rounds"], 0)
        self.assertEqual(result["reason"], "关键上下文超出字符预算")

    def test_keep_recent_pair(self):
        history = [("旧操作" * 500, "旧结果"), ("新操作", "新结果")]
        messages = build_context(7, None, "继续", history=history)
        self.assertEqual([item["content"] for item in messages[2:-1]], ["新操作", "新结果"])
        revoked = build_context(7, None, "继续", False, history)
        self.assertEqual(len(revoked), 3)
