from pydantic import BaseModel
from typing import List, Dict, Optional


class AIAnalyzeRequest(BaseModel):
    """AI分析请求"""
    subject: str  # subject1 或 subject4


class ChapterAnalysis(BaseModel):
    """章节分析"""
    chapter: str
    correct_rate: float
    total_questions: int
    correct_questions: int


class AIAnalyzeResponse(BaseModel):
    """AI分析响应"""
    weak_chapters: List[str]
    chapter_analysis: List[ChapterAnalysis]
    ai_report: str
    recommended_focus: List[str]


class AIRecommendRequest(BaseModel):
    """AI推荐请求"""
    subject: str  # subject1 或 subject4
    weak_chapters: List[str]
    question_count: int = 10


class RecommendedQuestion(BaseModel):
    """推荐题目"""
    question_id: int
    content: str
    question_type: str
    chapter: str
    difficulty: str


class AIRecommendResponse(BaseModel):
    """AI推荐响应"""
    questions: List[RecommendedQuestion]
    recommended_chapters: List[str]


class AIExplainRequest(BaseModel):
    """AI解析请求"""
    question_content: str
    options: Dict[str, str]
    correct_answer: str


class AIExplainResponse(BaseModel):
    """AI解析响应"""
    explanation: str
    key_points: List[str]
    difficulty_level: str


class ChatMessageRequest(BaseModel):
    """聊天消息请求"""
    message: str
    session_id: Optional[str] = None


class ChatMessageItem(BaseModel):
    """聊天消息项"""
    id: int
    role: str
    content: str
    created_at: str


class ChatMessageResponse(BaseModel):
    """聊天消息响应"""
    response: str
    session_id: str


class ChatHistoryResponse(BaseModel):
    """聊天历史响应"""
    messages: List[ChatMessageItem]
    session_id: str
