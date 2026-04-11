from sqlalchemy import Column, Integer, String, Text, JSON, DateTime, func, Index
from app.core.database import Base


class Question(Base):
    """题目模型"""
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    content = Column(Text, nullable=False, comment="题目内容")
    question_type = Column(String(20), nullable=False, comment="题目类型：single_choice-单选, multiple_choice-多选, judgment-判断")
    options = Column(JSON, nullable=False, comment="选项，格式：{'A': '选项内容', 'B': '选项内容'}")
    correct_answer = Column(String(50), nullable=False, comment="正确答案：单选存A/B/C/D，多选存A,B,C，判断存true/false")
    explanation = Column(Text, nullable=True, comment="答案解析")
    subject = Column(String(50), nullable=False, comment="科目：subject1-科目一, subject4-科目四")
    chapter = Column(String(100), nullable=True, comment="章节分类")
    difficulty = Column(String(20), nullable=True, default="medium", comment="难度：easy-简单, medium-中等, hard-困难")
    practice_count = Column(Integer, default=0, comment="被练习次数")
    correct_rate = Column(Integer, default=0, comment="平均正确率(百分比)")
    create_time = Column(DateTime, server_default=func.now(), comment="创建时间")
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")

    # 添加索引优化搜索性能
    __table_args__ = (
        Index('idx_subject_chapter', 'subject', 'chapter'),
        Index('idx_question_type', 'question_type'),
        Index('idx_content', 'content', mysql_length=100),  # MySQL需要指定前缀长度
    )
