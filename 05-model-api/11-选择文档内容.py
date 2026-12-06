"""从本地文档中选择相关段落，再交给模型回答问题。"""

# 运行前的依赖和密钥配置见 05-model-api/config/README.md。
# 在仓库根目录运行：.venv/bin/python '05-model-api/11-选择文档内容.py'
# 有匹配段落时会发送一次模型请求，按实际用量计费。

# Path：处理文件路径。
from pathlib import Path

# client：已配置的模型 API 客户端，用于发送请求；model：当前练习使用的模型名称。
from config.deepseek import client, model

# 读取之前学过的 FastAPI 章节说明。
document_path = Path(__file__).resolve().parent.parent / "04-fastapi" / "README.md"
document = document_path.read_text(encoding="utf-8")

# 按 Markdown 的二级标题拆分内容。分隔符两边的文字会成为列表中的元素。
# 这个例子只适合当前文档的简单结构，其他文件可能需要不同的拆分方式。
sections = document.split("\n## ")

# 用问题中的关键词筛选包含该文字的段落。
question = "FastAPI 的查询参数在哪里？"
keyword = "查询参数"
matching_sections = []
for section in sections:
    if keyword in section:
        matching_sections.append(section)

if not matching_sections:
    # 找不到材料时直接提示，避免让模型凭空补充文档内容。
    print("没有找到包含关键词的文档内容。")
else:
    # join() 把匹配段落合成一个字符串，段落之间用两个换行分隔。
    context = "\n\n".join(matching_sections)
    print("文档总字符数：", len(document))
    print("选中内容字符数：", len(context))
    print("选中段落数：", len(matching_sections))

    # 让模型仅参考选中的文档内容来回答问题。
    prompt = f"请根据以下文档回答问题。如果文档没有答案，请说明。\n\n问题：{question}\n\n文档：\n{context}"
    with client:
        response = client.responses.create(model=model, input=prompt)
    print("模型回答：", response.output_text)

# 练习结论：两个段落都含有「查询参数」，因此基本概念和参考文档都被选中。
# 简单关键词匹配可能选入不相关内容，也可能漏掉没有使用相同文字的相关内容。
