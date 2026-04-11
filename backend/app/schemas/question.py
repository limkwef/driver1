from pydantic import BaseModel, Field
from typing import Optional, Dict
from datetime import datetime


class QuestionBase(BaseModel):
    """题目基础模型"""
    content: str = Field(..., min_length=1, description="题目内容")
    question_type: str = Field(..., pattern="^(single_choice|multiple_choice|judgment)$", description="题目类型")
    options: Dict[str, str] = Field(..., description="选项，格式：{'A': '选项内容'}")
    correct_answer: str = Field(..., description="正确答案")
    explanation: Optional[str] = Field(None, description="答案解析")
    subject: str = Field(..., description="科目：subject1/subject4")
    chapter: Optional[str] = Field(None, description="章节")
    difficulty: str = Field(default="medium", pattern="^(easy|medium|hard)$", description="难度")


class QuestionCreate(QuestionBase):
    """创建题目模型"""
    pass


class QuestionUpdate(BaseModel):
    """更新题目模型"""
    content: Optional[str] = None
    question_type: Optional[str] = None
    options: Optional[Dict[str, str]] = None
    correct_answer: Optional[str] = None
    explanation: Optional[str] = None
    subject: Optional[str] = None
    chapter: Optional[str] = None
    difficulty: Optional[str] = None


class QuestionInDB(QuestionBase):
    """数据库中的题目模型"""
    id: int
    practice_count: int = 0
    correct_rate: int = 0
    create_time: datetime
    update_time: datetime

    class Config:
        from_attributes = True


class Question(QuestionInDB):
    """题目响应模型"""
    pass


class QuestionList(BaseModel):
    """题目列表响应"""
    items: list[Question]
    total: int
    page: int
    page_size: int


class QuestionSearchRequest(BaseModel):
    """题目搜索请求"""
    keyword: Optional[str] = Field(None, description="搜索关键词")
    subject: Optional[str] = Field(None, description="科目：subject1/subject4")
    chapter: Optional[str] = Field(None, description="章节")
    question_type: Optional[str] = Field(None, pattern="^(single_choice|multiple_choice|judgment)$", description="题目类型")
    page: int = Field(default=1, ge=1, description="页码")
    page_size: int = Field(default=20, ge=1, le=100, description="每页数量")


class QuestionSearchResult(BaseModel):
    """题目搜索结果"""
    id: int
    content: str
    question_type: str
    subject: str
    chapter: Optional[str]
    difficulty: str

    class Config:
        from_attributes = True


class QuestionSearchResponse(BaseModel):
    """题目搜索响应"""
    total: int
    page: int
    page_size: int
    questions: list[QuestionSearchResult]
