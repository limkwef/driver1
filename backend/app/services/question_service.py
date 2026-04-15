from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.question import Question
from app.schemas.question import QuestionCreate, QuestionUpdate


class QuestionService:
    """题目服务类"""

    @classmethod
    def get_question_by_id(cls, db: Session, question_id: int) -> Optional[Question]:
        """根据ID获取题目"""
        return db.query(Question).filter(Question.id == question_id).first()

    @classmethod
    def get_questions(
        cls,
        db: Session,
        subject: Optional[str] = None,
        chapter: Optional[str] = None,
        question_type: Optional[str] = None,
        difficulty: Optional[str] = None,
        page: int = 1,
        page_size: int = 20
    ) -> tuple[List[Question], int]:
        """获取题目列表（支持筛选和分页）"""
        query = db.query(Question)

        # 筛选条件
        if subject:
            query = query.filter(Question.subject == subject)
        if chapter:
            query = query.filter(Question.chapter == chapter)
        if question_type:
            query = query.filter(Question.question_type == question_type)
        if difficulty:
            query = query.filter(Question.difficulty == difficulty)

        # 获取总数
        total = query.count()

        # 分页
        questions = query.offset((page - 1) * page_size).limit(page_size).all()

        return questions, total

    @classmethod
    def get_random_questions(
        cls,
        db: Session,
        count: int = 10,
        subject: Optional[str] = None,
        question_type: Optional[str] = None
    ) -> List[Question]:
        """随机获取题目"""
        query = db.query(Question)

        if subject:
            query = query.filter(Question.subject == subject)
        if question_type:
            query = query.filter(Question.question_type == question_type)

        # 随机排序并限制数量
        questions = query.order_by(func.random()).limit(count).all()
        return questions

    @classmethod
    def get_chapters(cls, db: Session, subject: Optional[str] = None) -> List[str]:
        """获取所有章节（用于筛选）"""
        query = db.query(Question.chapter).distinct()

        if subject:
            query = query.filter(Question.subject == subject)

        chapters = [c[0] for c in query.all() if c[0]]
        return chapters

    @classmethod
    def create_question(cls, db: Session, question_data: QuestionCreate) -> Question:
        """创建题目"""
        db_question = Question(**question_data.model_dump())
        db.add(db_question)
        db.commit()
        db.refresh(db_question)
        return db_question

    @classmethod
    def update_question(
        cls,
        db: Session,
        question_id: int,
        question_data: QuestionUpdate
    ) -> Optional[Question]:
        """更新题目"""
        question = cls.get_question_by_id(db, question_id)
        if not question:
            return None

        update_data = question_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(question, field, value)

        db.commit()
        db.refresh(question)
        return question

    @classmethod
    def delete_question(cls, db: Session, question_id: int) -> bool:
        """删除题目"""
        question = cls.get_question_by_id(db, question_id)
        if not question:
            return False

        db.delete(question)
        db.commit()
        return True

    @classmethod
    def increment_practice_count(cls, db: Session, question_id: int):
        """增加题目练习次数"""
        question = cls.get_question_by_id(db, question_id)
        if question:
            question.practice_count += 1
            db.commit()

    @classmethod
    def update_correct_rate(cls, db: Session, question_id: int, is_correct: bool):
        """更新题目正确率"""
        question = cls.get_question_by_id(db, question_id)
        if not question:
            return

        # 简单的正确率计算：基于练习次数加权
        current_rate = question.correct_rate
        count = question.practice_count

        if is_correct:
            # 答对了，正确率上升
            new_rate = (current_rate * (count - 1) + 100) // count if count > 0 else 100
        else:
            # 答错了，正确率下降
            new_rate = (current_rate * (count - 1)) // count if count > 0 else 0

        question.correct_rate = new_rate
        db.commit()

    @classmethod
    def search_questions(
        cls,
        db: Session,
        keyword: Optional[str] = None,
        subject: Optional[str] = None,
        chapter: Optional[str] = None,
        question_type: Optional[str] = None,
        page: int = 1,
        page_size: int = 20
    ) -> tuple[List[Question], int]:
        """搜索题目（支持关键词和筛选）"""
        query = db.query(Question)

        # 关键词搜索（题目内容）
        if keyword:
            # 支持模糊搜索，去除前后空格
            keyword = keyword.strip()
            if len(keyword) >= 1:
                query = query.filter(Question.content.contains(keyword))

        # 筛选条件
        if subject:
            query = query.filter(Question.subject == subject)
        if chapter:
            query = query.filter(Question.chapter == chapter)
        if question_type:
            query = query.filter(Question.question_type == question_type)

        # 获取总数
        total = query.count()

        # 按ID排序并分页
        questions = query.order_by(Question.id).offset((page - 1) * page_size).limit(page_size).all()

        return questions, total
