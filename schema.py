# schema.py
from pydantic import BaseModel, Field

class PersonInfo(BaseModel):
    name: str = Field(description="用户姓名")
    gender: str = Field(description="性别，只能是'男'或'女'")
    age: int = Field(description="年龄，整数，18-80之间")
    education: str = Field(description="学历，如'本科'、'硕士'等")
    hometown: str = Field(description="籍贯，如'北京'、'上海'等")
    occupation: str = Field(description="职业")
    hobbies: str = Field(description="爱好，用中文逗号分隔，如'读书,旅行'")