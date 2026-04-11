from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, func
from app.core.database import Base


class UserAnswer(Base):
    """用户答题记录模型"""
    __tablename__ = "user_answers"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="用户ID")
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False, comment="题目ID")
    user_answer = Column(String(50), nullable=False, comment="用户答案")
    is_correct = Column(Boolean, nullable=False, comment="是否答对")
    create_time = Column(DateTime, server_default=func.now(), comment="答题时间")


class UserWrongQuestion(Base):
    """用户错题本模型"""
    __tablename__ = "user_wrong_questions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="用户ID")
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False, comment="题目ID")
    wrong_count = Column(Integer, default=1, comment="错误次数")
    last_wrong_time = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="最后错误时间")


class PracticeSession(Base):
    """练习会话记录模型"""
    __tablename__ = "practice_sessions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="用户ID")
    subject = Column(String(50), nullable=True, comment="科目")
    question_count = Column(Integer, nullable=False, comment="题目数量")
    correct_count = Column(Integer, default=0, comment="答对数量")
    create_time = Column(DateTime, server_default=func.now(), comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")


class UserFavorite(Base):
    """用户收藏夹模型"""
    __tablename__ = "user_favorites"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="用户ID")
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False, comment="题目ID")
    note = Column(String(500), nullable=True, comment="收藏备注")
    create_time = Column(DateTime, server_default=func.now(), comment="收藏时间")


class ExamSession(Base):
    """模拟考试会话模型"""
    __tablename__ = "exam_sessions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="用户ID")
    exam_type = Column(String(50), nullable=False, comment="考试类型：subject1-科目一, subject4-科目四")
    total_score = Column(Integer, nullable=False, default=100, comment="总分")
    passing_score = Column(Integer, nullable=False, default=90, comment="及格分数")
    question_count = Column(Integer, nullable=False, comment="题目数量")
    time_limit = Column(Integer, nullable=False, default=45, comment="时间限制(分钟)")
    user_score = Column(Integer, nullable=True, comment="用户得分")
    is_passed = Column(Boolean, nullable=True, comment="是否通过")
    start_time = Column(DateTime, server_default=func.now(), comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="考试时长(秒)")


class ExamQuestion(Base):
    """模拟考试题目关联模型"""
    __tablename__ = "exam_questions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    exam_session_id = Column(Integer, ForeignKey("exam_sessions.id"), nullable=False, comment="考试会话ID")
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False, comment="题目ID")
    question_order = Column(Integer, nullable=False, comment="题目顺序")
    user_answer = Column(String(50), nullable=True, comment="用户答案")
    is_correct = Column(Boolean, nullable=True, comment="是否答对")
    score = Column(Integer, nullable=False, default=1, comment="题目分值")
