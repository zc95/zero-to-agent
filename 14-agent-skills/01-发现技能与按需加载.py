"""比较发现阶段、读取正文、加载参考资料时的上下文。"""

# 在仓库根目录运行：.venv/bin/python '14-agent-skills/01-发现技能与按需加载.py'

# discover 读取元数据。
# instructions 读取正文与可选参考资料。
from review import discover, instructions

print("可用技能", discover())
for include_history in (False, True):
    content = instructions(include_history)
    print("需要处理经过", include_history, "总字符数", len(content))
    print(content)
    assert ("最后一条最近" in content) == include_history
