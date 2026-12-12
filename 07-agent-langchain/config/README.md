# 模型配置

`deepseek.py` 提供本章练习使用的客户端配置。首次运行时，在仓库根目录安装依赖，并从模板复制一份本地配置。

```zsh
.venv/bin/python -m pip install openai python-dotenv langchain-deepseek langchain
cp -n .env.example .env
```

打开仓库根目录的 `.env`，在 `DEEPSEEK_API_KEY=` 后填写自己的 DeepSeek API Key 并保存。也可以手动复制 `.env.example`，将副本命名为 `.env`。`.env.example` 是不包含真实密钥的模板，`.env` 已被 Git 忽略。

可在 `.env` 中设置 `DEEPSEEK_MODEL`，未设置时使用 `deepseek-flash`。同名环境变量优先。调用 DeepSeek API 按用量计费。
