"""用固定样例检查模型选择的工具和参数。"""

# 运行前的依赖和密钥配置见 07-agent-langchain/config/README.md。
# 在仓库根目录运行：.venv/bin/python '07-agent-langchain/10-检查工具选择.py'
# 每条样例发送一次模型请求，按实际用量计费。工具函数只用于定义接口。

# tool：将 Python 函数转换成 LangChain 工具。
from langchain.tools import tool
# ChatDeepSeek：创建 DeepSeek 模型对象。
from langchain_deepseek import ChatDeepSeek

# api_key：已配置的密钥；model：模型名称，这里用 model_name 作为别名。
from config.deepseek import api_key, model as model_name


# docstring 说明工具的用途，LangChain 会将它作为工具描述发给模型。
@tool
def get_task_status(task_id: int) -> dict:
    """根据任务编号查询任务是否完成。"""
    return {"task_id": task_id, "done": False}


@tool
def get_task_detail(task_id: int) -> dict:
    """根据任务编号查询任务标题和具体描述。"""
    return {"task_id": task_id, "title": "学习 Python", "description": "完成基础语法练习"}


# 每条样例依次保存问题、预期工具名、预期参数。
# task_id 用两个不同编号，检查模型是否从问题里取对了编号。
cases = [
    ("任务 7 完成了吗？", "get_task_status", {"task_id": 7}),
    ("任务 7 的具体描述是什么？", "get_task_detail", {"task_id": 7}),
    ("帮我看看编号 12 的任务做完没有。", "get_task_status", {"task_id": 12}),
    ("编号 12 的任务具体要做什么？", "get_task_detail", {"task_id": 12}),
]

llm = ChatDeepSeek(model=model_name, api_key=api_key)
# bind_tools() 把工具说明绑定到模型，invoke() 返回模型提出的调用。
model_with_tools = llm.bind_tools([get_task_status, get_task_detail])

passed_count = 0
# enumerate(..., start=1) 给样例编号，元组中的三项分别赋给三个变量。
for index, (question, expected_name, expected_args) in enumerate(cases, start=1):
    response = model_with_tools.invoke(question)
    # tool_calls 是解析成功的调用列表，包含工具名和参数。
    calls = response.tool_calls

    print(f"\n第 {index} 题：{question}")
    print("预期：", expected_name, expected_args)

    # 每道题预期恰好调用一个工具。没有调用或调用多个都算失败。
    # invalid_tool_calls 保存解析失败的调用。即使有一条可解析调用，另有解析失败的也算未通过。
    if len(calls) != 1 or response.invalid_tool_calls:
        print("未通过：需要恰好一个可解析的工具调用。")
        print("实际调用：", calls)
        continue

    # [0] 取唯一一条调用，name 和 args 分别是工具名和参数字典。
    call = calls[0]
    print("实际：", call["name"], call["args"])
    # 字典用 == 比较内容，参数缺失、多出或不同都会导致比较失败。
    if call["name"] == expected_name and call["args"] == expected_args:
        passed_count += 1
        print("通过")
    else:
        print("未通过：工具名或参数不符合预期。")

print(f"\n通过 {passed_count}/{len(cases)} 题")

# 练习结论：本次实测通过 3/4 题。第 3 题同时提出状态查询和详情查询。
# 该题只要求查询完成状态，额外的详情调用使它未通过。
