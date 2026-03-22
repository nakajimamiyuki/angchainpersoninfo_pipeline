LangChain 个人信息处理管道

一个基于 LangChain 和 Ollama 的自动化数据处理系统，用于生成、提取和验证用户自我介绍信息，并将结果持久化到 MySQL 数据库。


功能特性
🤖 多 Agent 协作：3 个智能体分别负责生成、提取、验证
📝 结构化数据提取：使用 Pydantic 模型确保数据格式规范
✅ 自动校验修正：检测无效数据并重新提取
💾 数据持久化：按时间戳分表存储原始、结构化、修正后数据
⏰ 定时调度：支持 APScheduler 定时执行（默认每 7 分钟）

| 组件                | 用途          |
| ----------------- | ----------- |
| LangChain         | LLM 应用框架    |
| Ollama (qwen3:8b) | 本地大语言模型     |
| Pydantic          | 数据验证与序列化    |
| PyMySQL           | MySQL 数据库连接 |
| APScheduler       | 定时任务调度      |

快速开始

1. 环境准备

确保已安装并启动 Ollama 服务：
bash

复制
# 安装 Ollama (如未安装)
curl -fsSL https://ollama.com/install.sh | sh

# 拉取模型
ollama pull qwen3:8b

# 启动服务
ollama serve

创建 MySQL 数据库：
sql


CREATE DATABASE PersonInfo CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
2. 安装依赖

bash


pip install -r requirements.txt

3. 配置

编辑 config.py：
Python


# MySQL 配置
MYSQL_HOST = "localhost"
MYSQL_PORT = 3306
MYSQL_USER = "root"
MYSQL_PASSWORD = "你的密码"  # ← 修改此处
MYSQL_DB = "PersonInfo"

# Ollama 配置
OLLAMA_MODEL = "qwen3:8b"
OLLAMA_BASE_URL = "http://localhost:11434"


4. 运行

bash


# 启动定时调度（首次运行将在 7 分钟后）
python main.py

# 或取消 main.py 中的注释，立即运行一次
数据结构

生成内容示例

JSON


[
  "张三，男，28岁，软件工程师，北京人，喜欢读书和旅行，硕士学历。",
  "李四，女，25岁，产品经理，上海人，爱好瑜伽和摄影，本科学历。"
]

提取的结构化数据 (PersonInfo)

| 字段           | 类型  | 说明        |
| ------------ | --- | --------- |
| `name`       | str | 用户姓名      |
| `gender`     | str | 性别（男/女）   |
| `age`        | int | 年龄（18-80） |
| `education`  | str | 学历        |
| `hometown`   | str | 籍贯        |
| `occupation` | str | 职业        |
| `hobbies`    | str | 爱好（逗号分隔）  |

数据库表结构

系统自动按时间戳创建以下表：

| 表名格式                   | 存储内容              |
| ---------------------- | ----------------- |
| `YYYYMMDD_HHMM_raw`    | 原始自我介绍文本（JSON 数组） |
| `YYYYMMDD_HHMM_struct` | 提取的结构化数据          |
| `YYYYMMDD_HHMM_fixed`  | 修正后的数据（如有无效数据）    |
