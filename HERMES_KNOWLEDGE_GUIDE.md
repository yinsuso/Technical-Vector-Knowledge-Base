# Hermes / Openclaw 知识库使用指南

## 概述

这是一个基于 LanceDB + BGE-small-zh-v1.5 的向量知识库，包含 **192 个技术领域的专业知识**，共 **7,322 个向量化片段**。

## 部署文件清单

将以下文件/目录放到 Hermes / Openclaw 的项目根目录下：

```
knowledge/
├── query_knowledge.py          # 知识库查询模块
├── lancedb_knowledge/          # LanceDB 向量数据库（完整目录）
├── bge-small-zh-v1___5/        # 嵌入模型
└── requirements_knowledge.txt  # Python 依赖列表
```

## 环境准备

```bash
pip3 install -r requirements_knowledge.txt
```

依赖项：
- `lancedb` — 向量数据库引擎
- `sentence-transformers` — 嵌入模型加载
- `torch` — PyTorch 运行时
- `transformers` — HuggingFace 模型框架
- `pyarrow` — 数据序列化
- `pyyaml` — YAML 解析
- `numpy` — 数值计算

## 快速测试

部署完成后，运行以下命令验证：

```bash
python query_knowledge.py "如何在Docker中构建镜像"
```

预期输出类似：

```
Query: 如何在Docker中构建镜像
------------------------------------------------------------

Result 1: [docker] (chunk 1/30)
  Description: Docker容器化专家...
  Content:
  # Docker 容器化专家
  ## 核心能力
  - Docker核心概念与架构
  - 镜像构建与优化
  ...
```

## Python API 使用

### 方式一：导入模块（推荐）

```python
from query_knowledge import search, search_raw

# 获取结构化结果列表
results = search("如何在K8s中部署一个有状态应用", top_k=5)

for r in results:
    print(f"[{r['skill_name']}] {r['skill_description']}")
    print(r['content'])
    print("---")

# 获取拼接好的文本上下文（适合直接给 LLM 做 prompt）
context = search_raw("Python异步编程的最佳实践")
# context 返回格式：
# [来源: python] (chunk 20/34)
# ...内容...
# ---
# [来源: rust] (chunk 12/40)
# ...内容...
```

### 方式二：命令行

```bash
# 文本输出
python query_knowledge.py "你的问题" 5

# JSON 输出（适合程序调用）
python query_knowledge.py --json "你的问题" 3
```

JSON 输出示例：

```json
[
  {
    "skill_name": "docker",
    "skill_description": "Docker容器化专家...",
    "content": "# Docker 容器化专家\n\n## 核心能力\n...",
    "chunk_index": 0,
    "total_chunks": 30
  }
]
```

路径查找优先级：

| 优先级 | 模型路径 | 数据库路径 |
|--------|---------|-----------|
| 1 | 环境变量 `KNOWLEDGE_MODEL_PATH` | 环境变量 `KNOWLEDGE_DB_PATH` |
| 2 | 脚本同目录 `bge-small-zh-v1___5/` | 脚本同目录 `lancedb_knowledge/` |
| 3 | `./bge-small-zh-v1___5` | — |
| 4 | 自动下载 `BAAI/bge-small-zh-v1.5` | — |

## API 参考

### `search(query: str, top_k: int = 5) -> list`

向量语义搜索，返回最相关的 `top_k` 条知识片段。

**参数：**
- `query` — 查询文本（中文、英文均可）
- `top_k` — 返回结果数量，默认 5

**返回值：** `list[dict]`，每个 dict 包含：

| 字段 | 类型 | 说明 |
|------|------|------|
| `skill_name` | str | 技能名称 |
| `skill_description` | str | 技能描述 |
| `content` | str | 知识片段内容（markdown 格式） |
| `chunk_index` | int | 当前片段在原文中的位置（0-based） |
| `total_chunks` | int | 原文总共被分成多少片段 |

### `search_raw(query: str, top_k: int = 5) -> str`

与 `search` 相同，但返回拼接后的纯文本，格式为：

```
[来源: {skill_name}] (chunk {n}/{total})
{content}

---
[来源: {skill_name}] (chunk {n}/{total})
{content}
```

适合直接拼接到 LLM 的 system prompt 或 context 中。

## 给 LLM 集成的推荐用法

```python
from query_knowledge import search_raw

def build_prompt(user_question: str) -> str:
    knowledge = search_raw(user_question, top_k=5)

    return f"""你是一个技术专家助手。请根据以下知识库内容回答用户问题。

## 知识库参考

{knowledge}

## 用户问题

{user_question}

请基于上述知识库内容回答。如果知识库中没有相关信息，请如实说明。"""
```

## 知识库覆盖范围

共 **192 个技术领域**，包括但不限于：

| 类别 | 示例 |
|------|------|
| 编程语言 | python, golang, rust, java, cpp, typescript, php, ruby, lua, scala, kotlin, swift |
| 前端 | react, vue, angular, nextjs, nuxtjs, svelte, solidjs, astro, vite, tailwind-css, html |
| 后端 | django, flask, fastapi, express, nestjs, spring-boot, laravel, dotnet |
| 数据库 | mysql, postgresql, mongodb, redis, sqlite, elasticsearch, clickhouse, prisma |
| 云原生 | docker, kubernetes, helm, terraform, ansible, gitops, dapr, istio |
| DevOps | git, github-actions, gitlab-ci, prometheus, grafana, elk-stack, observability |
| LLM/AI | llm-basics, llm-rag, llm-fine-tuning, langchain, llamaindex, huggingface, pytorch, tensorflow-keras |
| 系统设计 | system-design-basics, system-design-cases, system-design-distributed, design-patterns, microservices, ddd |
| 安全 | cybersecurity, owasp, web-security-testing, linux-security, win-security, oauth2-jwt |
| 其他 | regex, seo, mcp, webassembly, webrtc, websocket, graphql, grpc, protobuf |

## 性能指标

| 指标 | 数值 |
|------|------|
| 嵌入模型 | BAAI/bge-small-zh-v1.5 |
| 向量维度 | 512 |
| 模型大小 | ~100MB |
| 首次加载 | ~0.3 秒 |
| 单次查询 | ~0.1-0.4 秒（CPU） |
| 知识片段数 | 7,322 |
| 覆盖领域 | 192 |

## 注意事项

1. **纯 CPU 运行**：BGE-small 模型仅 4 层 Transformer，无需 GPU 即可快速查询
2. **中英双语**：模型对中文和英文查询都有良好支持
3. **首次查询稍慢**：模型会在首次查询时加载到内存（~0.3s），后续查询使用缓存
4. **数据库只读**：查询脚本不会修改 LanceDB 数据，多进程安全