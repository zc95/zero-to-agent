# 知识库与检索增强生成（RAG）

本章从项目文档问答开始，学习读取、切分文档并建立向量索引，再用固定问题检查检索结果、回答引用和证据不足时的表现。接着对比混合检索和重排的效果，练习文档修改后如何更新索引，了解长文本处理，最后把知识库检索接入 Agent。

## 运行

在仓库根目录安装依赖。先运行第 04 节，把[根 README](../README.md) 按标题切分并存入 LangChain 的 `InMemoryVectorStore`，再比较检索与重排结果。索引随进程结束释放。

```sh
.venv/bin/python -m pip install fastembed langchain-core langchain-deepseek langchain python-dotenv
.venv/bin/python '08-rag/04-向量入库与检索.py'
.venv/bin/python '08-rag/07-混合检索对比.py'
.venv/bin/python '08-rag/08-候选段落重排.py'
```

以上练习无需聊天模型密钥。首次运行时 FastEmbed 下载向量模型，第 08 节另需重排模型。第 05、06、11 节会调用 DeepSeek，运行前请完成[模型配置](../07-agent-langchain/config/README.md)。

第 07 节按关键词匹配数和向量排名对比检索效果。第 08 节只对向量检索返回的 8 个候选段落重排。修改根 README 后，可以先检查预期小节是否进入候选，再比较它在重排前后的名次。

## 基本概念

- **检索** 根据用户的问题，从已有文档中找出可能有用的段落。
- **检索增强生成（RAG）** 在生成回答前，把检索到的材料交给模型作为参考。
- **向量嵌入** 将文本转换成一组数字，便于按语义相似度查找候选段落。
- **向量库** 保存向量、原文和来源信息，根据问题向量找出相似的片段。
- **引用** 在回答中标明支持该说法的文档片段，方便回到原文核对。
- **混合检索** 合并关键词和向量两路检索的结果，利用原文用词和语义相似度寻找片段。
- **重排** 对初次检索找到的候选段落重新排序，将更相关的段落放在前面。

## 参考文档

- [RAG 原论文](https://arxiv.org/abs/2005.11401)
- [LangChain 检索文档](https://docs.langchain.com/oss/python/deepagents/retrieval#from-retrieval-to-rag)
- [FastEmbed 文本嵌入](https://qdrant.tech/documentation/embeddings/fastembed/)
- [FastEmbed 重排文档](https://qdrant.tech/documentation/fastembed/fastembed-rerankers/)
