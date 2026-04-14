from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

from app.schemas.question import Question


class AnswerSubmit(BaseModel):
    """提交答案请求模型"""
    question_id: int = Field(..., description="题目ID")
    user_answer: str = Field(..., description="用户答案")
    session_id: int = Field(..., description="练习会话ID")


class AnswerResult(BaseModel):
    """答题结果响应模型"""
    question_id: int = Field(..., description="题目ID")
    is_correct: bool = Field(..., description="是否答对")
    correct_answer: str = Field(..., description="正确答案")
    explanation: Optional[str] = Field(None, description="答案解析")


class PracticeQuestion(BaseModel):
    """练习题目模型（包含用户答案）"""
    question: Question
    user_answer: Optional[str] = Field(None, description="用户答案")
    is_correct: Optional[bool] = Field(None, description="是否答对")


class PracticeSessionCreate(BaseModel):
    """创建练习会话请求"""
    subject: Optional[str] = Field(None, description="科目")
    question_count: int = Field(default=10, ge=1, le=100, description="题目数量")


class PracticeSessionResponse(BaseModel):
    """练习会话响应"""
    session_id: int = Field(..., description="会话ID")
    questions: List[Question] = Field(..., description="题目列表")


class PracticeResult(BaseModel):
    """练习结果统计"""
    session_id: int = Field(..., description="会话ID")
    question_count: int = Field(..., description="总题数")
    correct_count: int = Field(..., description="答对题数")
    wrong_count: int = Field(..., description="答错题数")
    correct_rate: float = Field(..., description="正确率")


class WrongQuestion(BaseModel):
    """错题模型"""
    id: int
    question: Question
    wrong_count: int = Field(..., description="错误次数")
    last_wrong_time: datetime

    class Config:
        from_attributes = True


class WrongQuestionList(BaseModel):
    """错题列表响应"""
    items: List[WrongQuestion]
    total: int


class PracticeHistory(BaseModel):
    """练习历史记录"""
    id: int
    subject: Optional[str]
    question_count: int
    correct_count: int
    correct_rate: float
    create_time: datetime

    class Config:
        from_attributes = True


class WrongQuestionStats(BaseModel):
    """错题统计"""
    total_count: int = Field(..., description="错题总数")
    subject_stats: List[dict] = Field(..., description="按科目统计")
    type_stats: List[dict] = Field(..., description="按题型统计")


class AnswerRecord(BaseModel):
    """答题记录"""
    user_answer: str
    is_correct: bool
    create_time: datetime

    class Config:
        from_attributes = True


class WrongQuestionDetail(BaseModel):
    """错题详情"""
    question: Question
    wrong_count: int = Field(..., description="错误次数")
    last_wrong_time: datetime
    recent_answers: List[AnswerRecord] = Field(..., description="最近答题记录")


class WrongPracticeCreate(BaseModel):
    """错题练习请求"""
    subject: Optional[str] = Field(None, description="科目筛选")
    question_count: int = Field(default=10, ge=1, le=50, description="题目数量")


class FavoriteCreate(BaseModel):
    """添加收藏请求"""
    question_id: int = Field(..., description="题目ID")
    note: Optional[str] = Field(None, max_length=500, description="收藏备注")


class FavoriteUpdate(BaseModel):
    """更新收藏备注"""
    note: Optional[str] = Field(None, max_length=500, description="收藏备注")


class FavoriteItem(BaseModel):
    """收藏项模型"""
    id: int
    question: Question
    note: Optional[str] = Field(None, description="收藏备注")
    create_time: datetime

    class Config:
        from_attributes = True


class FavoriteList(BaseModel):
    """收藏列表响应"""
    items: List[FavoriteItem]
    total: int


class FavoriteStats(BaseModel):
    """收藏统计"""
    total_count: int = Field(..., description="收藏总数")
    subject_stats: List[dict] = Field(..., description="按科目统计")
    type_stats: List[dict] = Field(..., description="按题型统计")


class FavoritePracticeCreate(BaseModel):
    """收藏练习请求"""
    subject: Optional[str] = Field(None, description="科目筛选")
    question_count: int = Field(default=10, ge=1, le=50, description="题目数量")


class PracticeStats(BaseModel):
    """练习统计"""
    total_sessions: int = Field(..., description="总练习次数")
    total_questions: int = Field(..., description="总答题数")
    total_correct: int = Field(..., description="总答对数")
    overall_correct_rate: float = Field(..., description="总体正确率")
    exam_count: int = Field(..., description="考试次数")
    wrong_question_count: int = Field(..., description="错题数量")
    subject_stats: List[dict] = Field(..., description="按科目统计")


class PracticeHistoryList(BaseModel):
    """练习历史列表响应"""
    items: List[PracticeHistory]
    total: int


# 模拟考试相关模型
class ExamCreate(BaseModel):
    """创建模拟考试请求"""
    exam_type: str = Field(..., description="考试类型：subject1-科目一, subject4-科目四")
    question_count: int = Field(default=100, ge=1, le=120, description="题目数量")
    time_limit: int = Field(default=45, ge=1, le=120, description="时间限制(分钟)")


class ExamSessionResponse(BaseModel):
    """考试会话响应"""
    session_id: int = Field(..., description="考试会话ID")
    questions: List[Question] = Field(..., description="题目列表")
    exam_info: dict = Field(..., description="考试信息")


class ExamQuestionAnswer(BaseModel):
    """考试题目答案提交"""
    exam_session_id: int = Field(..., description="考试会话ID")
    question_order: int = Field(..., description="题目顺序")
    user_answer: str = Field(..., description="用户答案")


class ExamResult(BaseModel):
    """考试结果"""
    session_id: int = Field(..., description="考试会话ID")
    exam_type: str = Field(..., description="考试类型")
    question_count: int = Field(..., description="总题数")
    correct_count: int = Field(..., description="答对题数")
    wrong_count: int = Field(..., description="答错题数")
    user_score: int = Field(..., description="用户得分")
    passing_score: int = Field(..., description="及格分数")
    is_passed: bool = Field(..., description="是否通过")
    duration: int = Field(..., description="考试时长(分钟)")
    start_time: datetime = Field(..., description="开始时间")
    end_time: datetime = Field(..., description="结束时间")


class ExamQuestionResult(BaseModel):
    """考试题目结果"""
    question: Question
    user_answer: Optional[str] = Field(None, description="用户答案")
    correct_answer: str = Field(..., description="正确答案")
    is_correct: bool = Field(..., description="是否答对")
    score: int = Field(..., description="题目分值")


class ExamDetail(BaseModel):
    """考试详情"""
    result: ExamResult
    questions: List[ExamQuestionResult] = Field(..., description="题目结果列表")


class ExamHistory(BaseModel):
    """考试历史记录"""
    id: int
    exam_type: str
    question_count: int
    user_score: Optional[int] = None
    passing_score: int
    is_passed: Optional[bool] = None
    duration: Optional[int] = None
    start_time: datetime

    class Config:
        from_attributes = True


class ExamHistoryList(BaseModel):
    """考试历史列表响应"""
    items: List[ExamHistory]
    total: int
