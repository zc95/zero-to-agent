"""读取本地技术文档，将内容发送给模型并输出总结。"""

# 运行前的依赖和密钥配置见 05-model-api/config/README.md。
# 在仓库根目录运行：.venv/bin/python '05-model-api/04-总结本地文档.py'

# Path：处理文件路径。
from pathlib import Path

# client：已配置的模型 API 客户端，用于发送请求；model：当前练习使用的模型名称。
from config.deepseek import client, model

# __file__ 是当前脚本的位置。parent.parent 从脚本目录回到仓库根目录。
# / 是 pathlib 拼接路径的写法，这里指向已有的 FastAPI 章节说明。
document_path = Path(__file__).resolve().parent.parent / "04-fastapi" / "README.md"

# read_text() 读取整个文本文件，encoding 指定按 UTF-8 解码中文。
# document_content 是 Python 字符串，里面保存文档的实际文字。
document_content = document_path.read_text(encoding="utf-8")

# f 字符串中的 {document_content} 会替换为上面读到的文档内容。
# \n 表示换行，帮助模型区分任务要求和后面提供的文档。
prompt = f"请根据以下文档，用三句话总结 FastAPI 的用途和本章学习的内容。\n\n{document_content}"

# 将任务和文档内容作为一条用户消息发送。
messages = [{"role": "user", "content": prompt}]

with client:
    # 文档文字包含在 input 中，模型通过本次请求接收这些内容。
    response = client.responses.create(model=model, input=messages)

print(response.output_text)
