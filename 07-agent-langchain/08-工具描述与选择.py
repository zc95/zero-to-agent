"""对比不同工具描述下模型提出的工具选择。"""

# 运行前的依赖和密钥配置见 07-agent-langchain/config/README.md。
# 在仓库根目录运行：.venv/bin/python '07-agent-langchain/08-工具描述与选择.py'
# 本例向模型发送两次请求，按实际用量计费；只观察选择，不执行工具函数。
# 两次请求使用相同的问题、工具名称、参数和函数，仅调整工具描述。

# tool：将 Python 函数转换成 LangChain 工具。
from langchain.tools import tool
# ChatDeepSeek：创建 DeepSeek 模型对象。
from langchain_deepseek import ChatDeepSeek

# api_key：已配置的密钥；model：模型名称，这里用 model_name 作为别名。
from config.deepseek import api_key, model as model_name


# 两个函数仅用于定义工具；本例不会实际调用它们。
def get_task_status(task_id: int) -> dict:
    """查询任务完成状态。"""
    return {"task_id": task_id, "done": False}


def get_task_detail(task_id: int) -> dict:
    """查询任务详情。"""
    return {"task_id": task_id, "title": "学习 Python", "description": "完成基础语法练习"}


# 第一组描述比较接近，没有说明查询结果的区别。
# tool(...)(函数) 表示先配置工具名称和说明，再把原函数转换成工具对象。
vague_tools = [
    tool("get_task_status", description="查询任务信息。")(get_task_status),
    tool("get_task_detail", description="查询任务信息。")(get_task_detail),
]

# 第二组只修改描述，明确各自返回哪些信息。
clear_tools = [
    tool("get_task_status", description="查询任务是否完成，不查询任务描述。")(get_task_status),
    tool("get_task_detail", description="查询任务的标题和具体描述，不查询完成状态。")(get_task_detail),
]

# 固定模型和问题，两组使用完全相同的输入。
llm = ChatDeepSeek(model=model_name, api_key=api_key)
question = "请查询编号为 7 的任务的具体描述。"

# 分别用两组工具说明请求模型，观察它提出了哪些调用。
for label, tools in [("描述接近", vague_tools), ("描述清楚", clear_tools)]:
    print(f"\n{label}：")
    # bind_tools() 为这次调用提供可选工具；真正的模型请求发生在 invoke()。
    response = llm.bind_tools(tools).invoke(question)

    # tool_calls 是模型提出的工具调用列表，可能为空，也可能包含多个调用。
    if not response.tool_calls:
        print("模型没有提出工具调用：", response.content)
    else:
        for call in response.tool_calls:
            # name 是工具名称，args 是模型给出的参数字典。
            print("模型选择工具：", call["name"])
            print("调用参数：", call["args"])

# 练习结论：两组都选择了 get_task_detail，参数都是 task_id=7。
# 本次两组表现相同，单次对比不足以判断描述清晰度对工具选择的影响。
