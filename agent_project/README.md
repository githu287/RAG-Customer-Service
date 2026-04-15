# 扫地机器人智能客服（Agent + RAG）

基于 Streamlit + LangChain 构建的智能客服项目，面向扫地机器人场景，支持多轮对话、工具调用、知识库检索增强（RAG）以及报告生成。

## 功能特性

- 智能问答：通过 ReAct Agent 进行多轮对话
- RAG 检索增强：从本地知识库中召回相关内容并总结回答
- 工具调用：天气、用户位置、用户 ID、月份、外部数据读取等
- 报告模式：通过中间件切换提示词，支持报告生成场景
- 知识上传：在页面中上传 TXT 文件并写入向量库
- 会话持久化：聊天历史按用户写入本地 JSON

## 技术栈

- Python
- Streamlit
- LangChain
- ChromaDB
- OpenAI 兼容接口（当前配置为 SiliconFlow）

## 项目结构

```text
agent_project/
├── app.py                    # Streamlit 入口
├── agent/                    # Agent 逻辑、工具与中间件
├── rag/                      # 向量库与 RAG 服务
├── model/                    # 模型工厂
├── config/                   # YAML 配置
├── prompts/                  # 提示词模板
├── data/                     # 知识库原始数据
├── chat_history/             # 运行时会话记录（已在 .gitignore 忽略）
├── chroma_db/                # 向量库持久化目录（已在 .gitignore 忽略）
└── logs/                     # 日志目录（已在 .gitignore 忽略）
```

## 快速开始

### 1. 安装依赖

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
```

### 2. 配置模型与 API

编辑 `config/rag.yml`，至少确认以下字段：

- `chat_model_name`
- `embedding_model_name`
- `siliconflow_base_url`
- `siliconflow_api_key`

### 3. 启动项目

```bash
streamlit run app.py
```

启动后可在浏览器中看到两个标签页：

- 智能客服：进行多轮问答
- 知识库上传：上传 TXT 文档并写入向量库

### 4. （可选）批量初始化知识库

将知识文件放入 `data/` 目录，然后执行：

```bash
python -m rag.vector_store
```

## 配置文件说明

- `config/rag.yml`：模型与接口配置
- `config/chroma.yml`：向量库参数、分片参数、知识路径配置
- `config/prompts.yml`：提示词文件路径
- `config/agent.yml`：外部数据路径配置

## 上传 GitHub 前检查

1. 确认 `.gitignore` 已生效（日志、向量库、会话记录、密钥文件不应提交）
2. 确认 `config/rag.yml` 不包含真实密钥，建议改为占位值
3. 如密钥曾被提交过，先轮换密钥，再重写 Git 历史

示例（仅当该文件已经被 Git 跟踪时需要执行）：

```bash
git rm --cached config/rag.yml
```

## 常见问题

### 1. 依赖安装失败

- 先升级 pip：`python -m pip install --upgrade pip`
- 检查 Python 版本与网络代理设置

### 2. 回答不稳定或检索不到内容

- 检查 `config/chroma.yml` 中 `persist_directory` 与 `data_path` 是否正确
- 重新构建知识库并确认文件编码为 UTF-8

### 3. 页面无法启动

- 确认已激活虚拟环境
- 确认执行命令目录为项目根目录

## 许可

项目默认仅用于学习与演示，请根据你的实际需求补充 License。
