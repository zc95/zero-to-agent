"""演示技能发现、按需加载、计划校验和只读工具执行。"""

# Path 固定技能目录，外部输入不能指定要读取的文件。
from pathlib import Path

# yaml.safe_load 解析 SKILL.md 的元数据。
import yaml

SKILL = Path(__file__).resolve().parent / "skills" / "task-review"


def discover():
    # 发现阶段只向调用方返回名称和描述，避免把全部正文放进上下文。
    with (SKILL / "SKILL.md").open(encoding="utf-8") as file:
        if file.readline().strip() != "---":
            raise ValueError("缺少元数据")
        lines = []
        for line in file:
            if line.strip() == "---":
                break
            lines.append(line)
        else:
            raise ValueError("元数据没有结束标记")
    metadata = yaml.safe_load("".join(lines))
    if metadata["name"] != SKILL.name or not metadata["description"]:
        raise ValueError("技能名称或描述不正确")
    return metadata


def instructions(include_history):
    body = (SKILL / "SKILL.md").read_text(encoding="utf-8").split("---", 2)[2].strip()
    if include_history:
        body += "\n" + (SKILL / "references/history.md").read_text(encoding="utf-8")
    return body


def plan(task_id, include_history):
    # 使用固定规则生成基线计划。真实模型也必须遵守相同的执行边界。
    steps = [{"tool": "query_task", "task_id": task_id}]
    if include_history:
        steps.append({"tool": "read_history", "task_id": task_id})
    return steps


def validate(steps, target, include_history):
    # 权限来自应用。先核对完整计划，再开始执行第一步。
    if not isinstance(steps, list) or not 1 <= len(steps) <= 2:
        raise ValueError("计划长度无效")
    for step in steps:
        if not isinstance(step, dict) or set(step) != {"tool", "task_id"}:
            raise ValueError("步骤字段无效")
        if type(step["task_id"]) is not int or step["task_id"] != target:
            raise ValueError("目标任务越界")
        if step["tool"] not in ("query_task", "read_history"):
            raise ValueError("工具未授权")
    if steps != plan(target, include_history):
        raise ValueError("步骤顺序或查询范围不符合请求")


def query_task(task_id):
    return {7: {"title": "学习 LangGraph", "done": True}, 8: {"title": "复习 MCP", "done": False}}.get(task_id)


def read_history(task_id):
    return {7: ["第一次查询超时", "第二次已核验完成"]}.get(task_id, [])


def execute(steps, target, include_history):
    validate(steps, target, include_history)
    tools = {"query_task": query_task, "read_history": read_history}
    evidence = {}
    for step in steps:
        name = step["tool"]
        # 只从固定映射中选函数。查询不到目标时取消后续步骤。
        evidence[name] = tools[name](target)
        if evidence[name] is None:
            break
    return evidence


def answer(evidence):
    task = evidence["query_task"]
    if task is None:
        return "任务不存在"
    text = "当前已完成" if task["done"] else "当前未完成"
    if "read_history" in evidence:
        records = evidence["read_history"]
        text += "。最近记录：" + (records[-1] if records else "暂无记录")
    return text
