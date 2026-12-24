"""在同一组工具和权限下对比规则计划与模型计划。"""

# 在仓库根目录运行：.venv/bin/python '14-agent-skills/04-让Agent使用技能.py'

# json 解析模型返回的步骤列表。
import json
# ArgumentParser 读取命令行选项。
from argparse import ArgumentParser
# getenv 读取模型名称。
from os import getenv
# Path 定位根目录下的配置文件。
from pathlib import Path

# answer 只根据执行结果组织回答。
# discover 获取技能描述。
# execute 校验并执行计划。
# instructions 按需加载技能正文。
# plan 用固定规则生成计划。
from review import answer, discover, execute, instructions, plan


def propose(question, guide):
    # load_dotenv 仅在选择真实模型时读取配置。
    from dotenv import load_dotenv
    # ChatDeepSeek 沿用第 7 章的模型客户端。
    from langchain_deepseek import ChatDeepSeek

    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
    if not getenv("DEEPSEEK_API_KEY"):
        raise SystemExit("请先配置 DEEPSEEK_API_KEY")
    model = ChatDeepSeek(model=getenv("DEEPSEEK_MODEL", "deepseek-flash"), timeout=30,
                         max_retries=0, max_tokens=512)
    messages = [
        ("system", guide + "\n只返回 JSON 数组，每项只含 tool 和整数 task_id 两个字段。"),
        ("user", question),
    ]
    response = model.invoke(messages)
    return json.loads(response.content)


parser = ArgumentParser()
parser.add_argument("--live", action="store_true", help="向 DeepSeek 发送一次请求")
parser.add_argument("--history", action="store_true", help="同时查询处理经过")
args = parser.parse_args()

# 调用者选定技能和授权范围。模型不能自行扩大任务范围。
target = 7
question = f"任务 {target} 完成了吗？"
if args.history:
    question += "再告诉我最近的处理经过。"
print("使用技能", discover()["name"], "问题", question)
guide = instructions(args.history)
try:
    steps = propose(question, guide) if args.live else plan(target, args.history)
    print("候选计划", steps)
    evidence = execute(steps, target, args.history)
except (ValueError, TypeError) as error:
    raise SystemExit(f"计划无法执行：{error}") from error
print("工具结果", evidence)
print("回答", answer(evidence))
