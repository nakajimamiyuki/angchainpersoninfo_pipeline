# agents.py
# 该文件定义了用于生成和提取用户自我介绍信息的代理（Agents），使用 LangChain 和 Ollama 模型。

# 导入必要的模块
from langchain_community.chat_models import ChatOllama  # 用于与 Ollama 聊天模型交互
from langchain_core.prompts import ChatPromptTemplate  # 用于创建聊天提示模板
from langchain_core.output_parsers import PydanticOutputParser  # 用于解析输出为 Pydantic 模型
import json  # 用于处理 JSON 数据
from config import OLLAMA_MODEL, OLLAMA_BASE_URL  # 从配置文件导入 Ollama 模型和基础 URL
from pydantic import BaseModel, Field  # 导入 Pydantic 基础模型和字段定义

# 初始化大语言模型 (LLM)
# 使用 ChatOllama 类创建模型实例，设置模型名称、温度参数和基础 URL
llm = ChatOllama(
    model=OLLAMA_MODEL,  # 模型名称，从配置中获取
    temperature=0.7,  # 温度参数，控制生成文本的随机性，0.7 表示中等随机性
    base_url=OLLAMA_BASE_URL  # Ollama 服务的基础 URL
)

# 定义数据结构（使用原生 pydantic）
# 创建一个 Pydantic 模型类 PersonInfo，用于表示用户信息
class PersonInfo(BaseModel):
    name: str = Field(description="用户姓名")  # 用户的姓名，字符串类型
    gender: str = Field(description="性别，只能是'男'或'女'")  # 用户性别，限制为男或女
    age: int = Field(description="年龄，整数，18-80之间")  # 用户年龄，整数类型，范围 18-80
    education: str = Field(description="学历，如'本科'、'硕士'等")  # 用户学历，字符串类型
    hometown: str = Field(description="籍贯，如'北京'、'上海'等")  # 用户籍贯，字符串类型
    occupation: str = Field(description="职业")  # 用户职业，字符串类型
    hobbies: str = Field(description="爱好，用中文逗号分隔，如'读书,旅行'")  # 用户爱好，字符串类型，用逗号分隔

# Agent 1: 生成原始自我介绍
# 定义函数 generate_intros，用于生成指定数量的原始自我介绍文本
def generate_intros(num: int = 50):
    # 创建聊天提示模板，包含系统消息和用户消息
    prompt = ChatPromptTemplate.from_messages([
        ("system", "你是一个婚恋顾问，请生成 {num} 个中国用户的自我介绍。"),  # 系统角色：婚恋顾问
        ("user", "每个介绍需包含：姓名、性别、年龄、职业、籍贯、爱好、学历。语言自然，像真人写的。\n"  # 用户指令：指定介绍内容
                 "输出为纯 JSON 列表，每个元素是字符串。例如：[\"张三，男，28岁，工程师，北京人，喜欢读书，硕士。\"]\n"  # 输出格式示例
                 "不要包含任何其他内容。")  # 要求纯输出
    ])
    
    # 创建链：提示模板 -> LLM
    chain = prompt | llm
    # 调用链，传入参数 num
    response = chain.invoke({"num": str(num)})
    # 获取响应内容并去除空白
    raw_text = response.content.strip()
    
    # 尝试提取 JSON 数据
    try:
        # 如果响应包含 ```json 标记，则提取其中的 JSON
        if "```json" in raw_text:
            start = raw_text.find("```json") + 7  # 找到开始位置
            end = raw_text.rfind("```")  # 找到结束位置
            json_str = raw_text[start:end]  # 提取 JSON 字符串
        else:
            json_str = raw_text  # 否则直接使用原始文本
        
        # 解析 JSON 为列表
        intros = json.loads(json_str)
        # 如果是列表，则转换为字符串列表，并限制数量
        if isinstance(intros, list):
            return [str(item) for item in intros[:num]]
    except Exception as e:
        # 如果解析失败，打印错误信息
        print(f"解析失败: {e}")
    
    # 如果失败，返回默认示例列表
    return ["示例用户，男，30岁，程序员，北京人，喜欢读书，硕士学历。"] * num

# Agent 2 & 3: 提取并验证结构化信息
# 定义函数 extract_and_validate_intro，用于从自我介绍文本中提取结构化信息
def extract_and_validate_intro(intro_text: str) -> dict:
    # 创建 Pydantic 输出解析器，使用 PersonInfo 模型
    parser = PydanticOutputParser(pydantic_object=PersonInfo)
    
    # 创建提示模板
    prompt = ChatPromptTemplate.from_messages([
        ("system", "你是一个信息提取专家。"),  # 系统角色：信息提取专家
        ("user", "从以下自我介绍中提取结构化信息：\n{intro}\n\n{format_instructions}")  # 用户指令：提取信息并遵循格式
    ]).partial(format_instructions=parser.get_format_instructions())  # 部分填充格式指令
    
    # 创建链：提示 -> LLM -> 解析器
    chain = prompt | llm | parser
    
    try:
        # 调用链，传入自我介绍文本
        result = chain.invoke({"intro": intro_text})
        # 返回结果的字典形式
        return result.dict()
    except Exception as e:
        # 如果提取失败，打印错误并返回默认值
        print(f"提取失败: {e}")
        return {
            "name": "未知",
            "gender": "男",
            "age": 30,
            "education": "本科",
            "hometown": "北京",
            "occupation": "工程师",
            "hobbies": "读书"
        }

# 定义函数 is_valid_info，用于验证提取的信息是否有效
def is_valid_info(info: dict) -> bool:
    # 检查姓名不为未知，性别为男或女，年龄为整数且在 18-80 之间
    return (
        info.get("name") != "未知" and  # 姓名有效
        info.get("gender") in ["男", "女"] and  # 性别有效
        isinstance(info.get("age"), int) and 18 <= info["age"] <= 80  # 年龄有效
    )