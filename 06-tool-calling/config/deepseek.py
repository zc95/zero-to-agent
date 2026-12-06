"""结构化输出与工具调用练习使用的客户端和模型配置。"""

# os 用来读取环境变量，Path 用来处理文件路径，二者都是 Python 标准库。
import os
from pathlib import Path

# load_dotenv 读取 .env 文件，OpenAI 是发送 API 请求的客户端类。
from dotenv import load_dotenv
from openai import OpenAI

# __file__ 是当前文件的路径，parents[2] 指向仓库根目录。
# load_dotenv() 将 .env 中的配置加载到环境变量，已有的同名环境变量优先。
load_dotenv(Path(__file__).resolve().parents[2] / ".env")

# os.getenv() 从环境变量读取密钥，未设置时返回 None。
api_key = os.getenv("DEEPSEEK_API_KEY")

# 没有配置密钥或密钥为空时，显示配置说明并结束程序。
if not api_key:
    raise SystemExit("请先配置 DEEPSEEK_API_KEY，操作见 06-tool-calling/config/README.md。")

# 读取模型名；未设置 DEEPSEEK_MODEL 时使用默认值 deepseek-flash。
model = os.getenv("DEEPSEEK_MODEL", "deepseek-flash")

# 用密钥和 DeepSeek 的服务地址创建客户端，供练习脚本发送请求。
client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
