# Hermes / Openclaw 技术向量知识库

基于 LanceDB + BGE-small-zh-v1.5 的轻量级技术领域向量知识库，包含 **192 个技术领域** 的专业知识，共 **7,322 个向量化片段**。

---

## ✨ 特性

- **轻量级部署**: 仅需 ~100MB 模型文件，支持纯 CPU 运行
- **中英双语**: 对中文和英文查询都有良好支持
- **快速响应**: 首次加载 ~0.3 秒，后续查询 ~0.1-0.4 秒
- **多进程安全**: 数据库只读设计，支持并发查询
- **灵活集成**: 提供 Python API 和命令行两种使用方式

---

## 📋 使用场景

### 1. 增强小参数模型的编程能力

将此知识库与 LLaMA-2-7B、Qwen-7B、Mistral-7B 等小参数模型集成，显著提升其技术问答能力：

```python
from query_knowledge import search_raw

def enhance_llm_with_knowledge(llm, user_question):
    knowledge = search_raw(user_question, top_k=5)
    prompt = f"""基于以下知识库回答问题：
    
{knowledge}

用户问题：{user_question}

请基于知识库内容回答，若知识库无相关信息请如实说明。"""
    return llm.generate(prompt)
```

### 2. 本地技术文档助手

无需联网即可查询技术知识，保护隐私：

```bash
python query_knowledge.py "如何实现Python异步编程"
```

### 3. CI/CD 自动化助手

在自动化流程中集成技术知识检索：

```python
results = search("GitLab CI 缓存配置最佳实践")
# 将结果注入到自动化脚本中
```

### 4. IDE 插件集成

作为代码编辑器的智能提示后端：

```python
context = search_raw("React useEffect 依赖数组", top_k=3)
# 返回的上下文可用于代码补全建议
```

### 5. 技术支持机器人

为客服系统提供技术知识库支持：

```python
def customer_support_bot(user_query):
    knowledge = search_raw(user_query, top_k=3)
    # 将知识注入到机器人回复中
    return generate_response(user_query, knowledge)
```

---

## 🚀 快速开始

### 环境要求

- Python 3.8+
- 无需 GPU（纯 CPU 运行）

### 安装依赖

```bash
pip3 install -r requirements_knowledge.txt
```

### 快速测试

```bash
python query_knowledge.py "如何在Docker中构建镜像"
```

预期输出：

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

---

## 📖 API 使用

### Python API

```python
from query_knowledge import search, search_raw

# 获取结构化结果
results = search("K8s有状态应用部署", top_k=5)
for r in results:
    print(f"[{r['skill_name']}] {r['content']}")

# 获取拼接好的上下文（适合直接给LLM使用）
context = search_raw("Python异步编程最佳实践")
```

### 命令行

```bash
# 文本输出
python query_knowledge.py "你的问题" 5

# JSON 输出（适合程序调用）
python query_knowledge.py --json "你的问题" 3
```

---

## 📊 知识库覆盖范围

共 **192 个技术领域**，涵盖：

| 类别 | 示例 |
|------|------|
| 编程语言 | Python, Go, Rust, Java, C++, TypeScript |
| 前端框架 | React, Vue, Angular, Next.js, Nuxt.js |
| 后端框架 | Django, Flask, FastAPI, NestJS, Spring Boot |
| 数据库 | MySQL, PostgreSQL, MongoDB, Redis, Elasticsearch |
| 云原生 | Docker, Kubernetes, Helm, Terraform, Istio |
| DevOps | Git, GitHub Actions, Prometheus, Grafana |
| AI/LLM | LLM RAG, LangChain, PyTorch, TensorFlow |
| 系统设计 | Microservices, Design Patterns, DDD |
| 安全 | OWASP, OAuth2, Web Security |

---

## ⚡ 性能指标

| 指标 | 数值 |
|------|------|
| 嵌入模型 | BAAI/bge-small-zh-v1.5 |
| 向量维度 | 512 |
| 模型大小 | ~100MB |
| 首次加载 | ~0.3 秒 |
| 单次查询 | ~0.1-0.4 秒（CPU） |
| 知识片段数 | 7,322 |
| 覆盖领域 | 192 |

---

## 📁 项目结构

```
├── query_knowledge.py          # 知识库查询模块
├── lancedb_knowledge/          # LanceDB 向量数据库
│   └── knowledge.lance/        # 向量数据文件
├── bge-small-zh-v1___5/        # BGE-small-zh-v1.5 嵌入模型
├── requirements_knowledge.txt  # Python 依赖列表
├── HERMES_KNOWLEDGE_GUIDE.md   # 详细使用指南
└── README.md                   # 项目说明
```

---

## 🔧 配置

### 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `KNOWLEDGE_DB_PATH` | 向量数据库路径 | `./lancedb_knowledge` |
| `KNOWLEDGE_MODEL_PATH` | 嵌入模型路径 | `./bge-small-zh-v1___5` |

### 路径查找优先级

1. 环境变量指定路径
2. 脚本同目录下的模型/数据库
3. 自动从 HuggingFace 下载

---

## 💡 推荐用法

### 与 LLM 集成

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

---

## 📝 许可证

MIT License

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

**注意**: 本知识库为只读设计，查询操作不会修改数据库内容。如需扩展知识，请联系维护者。