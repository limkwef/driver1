from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.user_answer import UserAnswer, UserWrongQuestion, PracticeSession, ExamSession, ExamQuestion
from app.models.question import Question
from app.services.question_service import QuestionService


class PracticeService:
    """练习服务类"""

    @classmethod
    def check_answer(cls, question: Question, user_answer: str) -> bool:
        """检查答案是否正确"""
        if not question or not user_answer:
            return False

        correct_answer = question.correct_answer

        # 判断题：true/false
        if question.question_type == "judgment":
            return user_answer.lower() == correct_answer.lower()

        # 多选题：A,B,C 格式，需要排序后比较
        if question.question_type == "multiple_choice":
            user_answers = sorted(user_answer.upper().split(','))
            correct_answers = sorted(correct_answer.upper().split(','))
            return user_answers == correct_answers

        # 单选题：直接比较
        return user_answer.upper() == correct_answer.upper()

    @classmethod
    def submit_answer(
        cls,
        db: Session,
        user_id: int,
        question_id: int,
        user_answer: str,
        session_id: int
    ) -> dict:
        """提交答案并返回结果"""
        # 获取题目
        question = QuestionService.get_question_by_id(db, question_id)
        if not question:
            raise ValueError("Question not found")

        # 检查答案
        is_correct = cls.check_answer(question, user_answer)

        # 保存答题记录
        answer_record = UserAnswer(
            user_id=user_id,
            question_id=question_id,
            user_answer=user_answer,
            is_correct=is_correct
        )
        db.add(answer_record)

        # 更新题目统计
        QuestionService.increment_practice_count(db, question_id)
        QuestionService.update_correct_rate(db, question_id, is_correct)

        # 如果答错，添加到错题本
        if not is_correct:
            cls.add_to_wrong_questions(db, user_id, question_id)

        # 更新练习会话的正确答案数量
        if is_correct:
            session = db.query(PracticeSession).filter(
                PracticeSession.id == session_id,
                PracticeSession.user_id == user_id
            ).first()
            if session and session.correct_count < session.question_count:
                session.correct_count += 1

        db.commit()

        return {
            "question_id": question_id,
            "is_correct": is_correct,
            "correct_answer": question.correct_answer,
            "explanation": question.explanation
        }

    @classmethod
    def add_to_wrong_questions(cls, db: Session, user_id: int, question_id: int):
        """添加或更新错题本"""
        wrong_question = db.query(UserWrongQuestion).filter(
            UserWrongQuestion.user_id == user_id,
            UserWrongQuestion.question_id == question_id
        ).first()

        if wrong_question:
            # 已存在，增加错误次数
            wrong_question.wrong_count += 1
        else:
            # 新建记录
            wrong_question = UserWrongQuestion(
                user_id=user_id,
                question_id=question_id,
                wrong_count=1
            )
            db.add(wrong_question)

        db.commit()

    @classmethod
    def remove_from_wrong_questions(
        cls,
        db: Session,
        user_id: int,
        question_id: int
    ) -> bool:
        """从错题本移除"""
        wrong_question = db.query(UserWrongQuestion).filter(
            UserWrongQuestion.user_id == user_id,
            UserWrongQuestion.question_id == question_id
        ).first()

        if wrong_question:
            db.delete(wrong_question)
            db.commit()
            return True

        return False

    @classmethod
    def get_wrong_questions(
        cls,
        db: Session,
        user_id: int,
        page: int = 1,
        page_size: int = 20
    ) -> tuple[List[dict], int]:
        """获取用户的错题列表"""
        query = db.query(UserWrongQuestion).filter(
            UserWrongQuestion.user_id == user_id
        )

        total = query.count()

        wrong_questions = query.order_by(
            UserWrongQuestion.last_wrong_time.desc()
        ).offset((page - 1) * page_size).limit(page_size).all()

        # 组装结果
        result = []
        for wq in wrong_questions:
            question = QuestionService.get_question_by_id(db, wq.question_id)
            if question:
                result.append({
                    "id": wq.id,
                    "question": question,
                    "wrong_count": wq.wrong_count,
                    "last_wrong_time": wq.last_wrong_time
                })

        return result, total

    @classmethod
    def create_practice_session(
        cls,
        db: Session,
        user_id: int,
        subject: Optional[str] = None,
        question_count: int = 10
    ) -> dict:
        """创建练习会话"""
        # 获取随机题目
        questions = QuestionService.get_random_questions(
            db=db,
            count=question_count,
            subject=subject
        )

        if not questions:
            raise ValueError("No questions available")

        # 创建会话记录
        session = PracticeSession(
            user_id=user_id,
            subject=subject,
            question_count=len(questions)
        )
        db.add(session)
        db.commit()
        db.refresh(session)

        return {
            "session_id": session.id,
            "questions": questions
        }

    @classmethod
    def get_practice_result(
        cls,
        db: Session,
        session_id: int,
        user_id: int
    ) -> Optional[dict]:
        """获取练习结果统计"""
        session = db.query(PracticeSession).filter(
            PracticeSession.id == session_id,
            PracticeSession.user_id == user_id
        ).first()

        if not session:
            return None

        # 统计答对题数
        correct_count = session.correct_count
        question_count = session.question_count
        wrong_count = question_count - correct_count
        correct_rate = (correct_count / question_count * 100) if question_count > 0 else 0

        return {
            "session_id": session_id,
            "question_count": question_count,
            "correct_count": correct_count,
            "wrong_count": wrong_count,
            "correct_rate": round(correct_rate, 2)
        }

    @classmethod
    def get_practice_history(
        cls,
        db: Session,
        user_id: int,
        page: int = 1,
        page_size: int = 20
    ) -> tuple[List[PracticeSession], int]:
        """获取练习历史"""
        query = db.query(PracticeSession).filter(
            PracticeSession.user_id == user_id
        ).order_by(PracticeSession.create_time.desc())

        total = query.count()
        sessions = query.offset((page - 1) * page_size).limit(page_size).all()

        # 为每个会话计算正确答案数量
        for session in sessions:
            # 计算该会话期间的正确答案数量
            correct_count = db.query(func.count(UserAnswer.id)).filter(
                UserAnswer.user_id == user_id,
                UserAnswer.is_correct == True,
                UserAnswer.create_time >= session.create_time,
                UserAnswer.create_time <= (session.end_time or func.now())
            ).scalar() or 0
            session.correct_count = correct_count

        return sessions, total

    @classmethod
    def delete_practice_session(
        cls,
        db: Session,
        session_id: int,
        user_id: int
    ) -> bool:
        """删除练习记录"""
        session = db.query(PracticeSession).filter(
            PracticeSession.id == session_id,
            PracticeSession.user_id == user_id
        ).first()

        if session:
            db.delete(session)
            db.commit()
            return True

        return False

    @classmethod
    def batch_delete_practice_sessions(
        cls,
        db: Session,
        session_ids: List[int],
        user_id: int
    ) -> int:
        """批量删除练习记录"""
        # 过滤出属于当前用户的记录
        sessions = db.query(PracticeSession).filter(
            PracticeSession.id.in_(session_ids),
            PracticeSession.user_id == user_id
        ).all()

        # 批量删除
        for session in sessions:
            db.delete(session)

        db.commit()

        return len(sessions)

    @classmethod
    def get_last_practice_time(
        cls,
        db: Session,
        user_id: int
    ) -> Optional[str]:
        """获取用户最后一次练习的时间"""
        # 查询用户最后一次练习的时间
        last_session = db.query(PracticeSession).filter(
            PracticeSession.user_id == user_id
        ).order_by(PracticeSession.create_time.desc()).first()
        
        if last_session:
            return last_session.create_time.isoformat()
        
        # 如果没有练习记录，返回None
        return None

    @classmethod
    def get_last_exam_time(
        cls,
        db: Session,
        user_id: int
    ) -> Optional[str]:
        """获取用户最后一次考试的时间"""
        # 查询用户最后一次考试的时间
        from app.models.user_answer import ExamSession
        last_exam = db.query(ExamSession).filter(
            ExamSession.user_id == user_id
        ).order_by(ExamSession.end_time.desc()).first()
        
        if last_exam and last_exam.end_time:
            return last_exam.end_time.isoformat()
        
        # 如果没有考试记录，返回None
        return None

    @classmethod
    def update_session_result(
        cls,
        db: Session,
        session_id: int,
        user_id: int,
        correct_count: int
    ) -> bool:
        """更新会话结果"""
        session = db.query(PracticeSession).filter(
            PracticeSession.id == session_id,
            PracticeSession.user_id == user_id
        ).first()

        if session:
            session.correct_count = correct_count
            session.end_time = func.now()
            db.commit()
            return True

        return False

    @classmethod
    def get_wrong_questions_for_practice(
        cls,
        db: Session,
        user_id: int,
        subject: Optional[str] = None,
        question_count: int = 10
    ) -> List[dict]:
        """获取错题用于练习"""
        from app.schemas.question import Question as QuestionSchema
        
        query = db.query(UserWrongQuestion).filter(
            UserWrongQuestion.user_id == user_id
        )

        wrong_questions = query.order_by(
            UserWrongQuestion.wrong_count.desc(),
            UserWrongQuestion.last_wrong_time.desc()
        ).all()

        questions = []
        for wq in wrong_questions:
            question = QuestionService.get_question_by_id(db, wq.question_id)
            if question:
                if subject and question.subject != subject:
                    continue
                question_dict = QuestionSchema.model_validate(question).model_dump()
                questions.append(question_dict)

        import random
        if len(questions) > question_count:
            questions = random.sample(questions, question_count)

        return questions

    @classmethod
    def get_wrong_question_stats(
        cls,
        db: Session,
        user_id: int
    ) -> dict:
        """获取错题统计"""
        total_count = db.query(UserWrongQuestion).filter(
            UserWrongQuestion.user_id == user_id
        ).count()

        subject_stats = db.query(
            Question.subject,
            func.count(UserWrongQuestion.id).label('count')
        ).join(
            UserWrongQuestion, Question.id == UserWrongQuestion.question_id
        ).filter(
            UserWrongQuestion.user_id == user_id
        ).group_by(Question.subject).all()

        type_stats = db.query(
            Question.question_type,
            func.count(UserWrongQuestion.id).label('count')
        ).join(
            UserWrongQuestion, Question.id == UserWrongQuestion.question_id
        ).filter(
            UserWrongQuestion.user_id == user_id
        ).group_by(Question.question_type).all()

        return {
            "total_count": total_count,
            "subject_stats": [{"subject": s.subject, "count": s.count} for s in subject_stats],
            "type_stats": [{"type": t.question_type, "count": t.count} for t in type_stats]
        }

    @classmethod
    def get_wrong_question_detail(
        cls,
        db: Session,
        user_id: int,
        question_id: int
    ) -> Optional[dict]:
        """获取错题详情"""
        wrong_question = db.query(UserWrongQuestion).filter(
            UserWrongQuestion.user_id == user_id,
            UserWrongQuestion.question_id == question_id
        ).first()

        if not wrong_question:
            return None

        question = QuestionService.get_question_by_id(db, question_id)
        if not question:
            return None

        answer_records = db.query(UserAnswer).filter(
            UserAnswer.user_id == user_id,
            UserAnswer.question_id == question_id
        ).order_by(UserAnswer.create_time.desc()).limit(5).all()

        return {
            "question": question,
            "wrong_count": wrong_question.wrong_count,
            "last_wrong_time": wrong_question.last_wrong_time,
            "recent_answers": [
                {
                    "user_answer": r.user_answer,
                    "is_correct": r.is_correct,
                    "create_time": r.create_time
                } for r in answer_records
            ]
        }

    @classmethod
    def add_favorite(
        cls,
        db: Session,
        user_id: int,
        question_id: int,
        note: Optional[str] = None
    ) -> dict:
        """添加收藏"""
        from app.models.user_answer import UserFavorite

        existing = db.query(UserFavorite).filter(
            UserFavorite.user_id == user_id,
            UserFavorite.question_id == question_id
        ).first()

        if existing:
            if note is not None:
                existing.note = note
                db.commit()
            return {"id": existing.id, "is_new": False}

        question = QuestionService.get_question_by_id(db, question_id)
        if not question:
            raise ValueError("Question not found")

        favorite = UserFavorite(
            user_id=user_id,
            question_id=question_id,
            note=note
        )
        db.add(favorite)
        db.commit()
        db.refresh(favorite)

        return {"id": favorite.id, "is_new": True}

    @classmethod
    def remove_favorite(cls, db: Session, user_id: int, question_id: int) -> bool:
        """取消收藏"""
        from app.models.user_answer import UserFavorite

        favorite = db.query(UserFavorite).filter(
            UserFavorite.user_id == user_id,
            UserFavorite.question_id == question_id
        ).first()

        if favorite:
            db.delete(favorite)
            db.commit()
            return True

        return False

    @classmethod
    def is_favorited(cls, db: Session, user_id: int, question_id: int) -> bool:
        """检查是否已收藏"""
        from app.models.user_answer import UserFavorite

        return db.query(UserFavorite).filter(
            UserFavorite.user_id == user_id,
            UserFavorite.question_id == question_id
        ).first() is not None

    @classmethod
    def get_favorites(
        cls,
        db: Session,
        user_id: int,
        page: int = 1,
        page_size: int = 20,
        subject: Optional[str] = None
    ) -> tuple[List[dict], int]:
        """获取收藏列表"""
        from app.models.user_answer import UserFavorite

        query = db.query(UserFavorite).filter(UserFavorite.user_id == user_id)

        total = query.count()

        favorites = query.order_by(
            UserFavorite.create_time.desc()
        ).offset((page - 1) * page_size).limit(page_size).all()

        result = []
        for fav in favorites:
            question = QuestionService.get_question_by_id(db, fav.question_id)
            if question:
                if subject and question.subject != subject:
                    continue
                result.append({
                    "id": fav.id,
                    "question": question,
                    "note": fav.note,
                    "create_time": fav.create_time
                })

        return result, total

    @classmethod
    def get_favorite_stats(cls, db: Session, user_id: int) -> dict:
        """获取收藏统计"""
        from app.models.user_answer import UserFavorite

        total_count = db.query(UserFavorite).filter(
            UserFavorite.user_id == user_id
        ).count()

        subject_stats = db.query(
            Question.subject,
            func.count(UserFavorite.id).label('count')
        ).join(
            UserFavorite, Question.id == UserFavorite.question_id
        ).filter(
            UserFavorite.user_id == user_id
        ).group_by(Question.subject).all()

        type_stats = db.query(
            Question.question_type,
            func.count(UserFavorite.id).label('count')
        ).join(
            UserFavorite, Question.id == UserFavorite.question_id
        ).filter(
            UserFavorite.user_id == user_id
        ).group_by(Question.question_type).all()

        return {
            "total_count": total_count,
            "subject_stats": [{"subject": s.subject, "count": s.count} for s in subject_stats],
            "type_stats": [{"type": t.question_type, "count": t.count} for t in type_stats]
        }

    @classmethod
    def get_favorites_for_practice(
        cls,
        db: Session,
        user_id: int,
        subject: Optional[str] = None,
        question_count: int = 10
    ) -> List[dict]:
        """获取收藏题目用于练习"""
        from app.models.user_answer import UserFavorite
        from app.schemas.question import Question as QuestionSchema

        query = db.query(UserFavorite).filter(
            UserFavorite.user_id == user_id
        )

        favorites = query.order_by(
            UserFavorite.create_time.desc()
        ).all()

        questions = []
        for fav in favorites:
            question = QuestionService.get_question_by_id(db, fav.question_id)
            if question:
                if subject and question.subject != subject:
                    continue
                question_dict = QuestionSchema.model_validate(question).model_dump()
                questions.append(question_dict)

        import random
        if len(questions) > question_count:
            questions = random.sample(questions, question_count)

        return questions

    @classmethod
    def get_user_practice_stats(cls, db: Session, user_id: int) -> dict:
        """获取用户练习统计"""
        from app.models.user_answer import ExamSession, UserWrongQuestion
        
        # 练习统计
        total_sessions = db.query(PracticeSession).filter(
            PracticeSession.user_id == user_id
        ).count()

        sessions = db.query(PracticeSession).filter(
            PracticeSession.user_id == user_id
        ).all()

        total_questions = sum(s.question_count for s in sessions)
        total_correct = sum(s.correct_count for s in sessions)
        overall_correct_rate = (total_correct / total_questions * 100) if total_questions > 0 else 0

        # 考试统计
        exam_count = db.query(ExamSession).filter(
            ExamSession.user_id == user_id
        ).count()

        # 错题统计
        wrong_question_count = db.query(UserWrongQuestion).filter(
            UserWrongQuestion.user_id == user_id
        ).count()

        subject_stats = db.query(
            PracticeSession.subject,
            func.count(PracticeSession.id).label('session_count'),
            func.sum(PracticeSession.question_count).label('question_count'),
            func.sum(PracticeSession.correct_count).label('correct_count')
        ).filter(
            PracticeSession.user_id == user_id,
            PracticeSession.subject.isnot(None)
        ).group_by(PracticeSession.subject).all()

        return {
            "total_sessions": total_sessions,
            "total_questions": total_questions,
            "total_correct": total_correct,
            "overall_correct_rate": round(overall_correct_rate, 2),
            "exam_count": exam_count,
            "wrong_question_count": wrong_question_count,
            "subject_stats": [
                {
                    "subject": s.subject,
                    "session_count": s.session_count,
                    "question_count": s.question_count,
                    "correct_count": s.correct_count
                } for s in subject_stats
            ]
        }

    # ==================== 模拟考试相关方法 ====================

    @classmethod
    def start_exam(
        cls,
        db: Session,
        user_id: int,
        exam_type: str,
        question_count: int = 100,
        time_limit: int = 45
    ) -> dict:
        """开始模拟考试"""
        # 验证题目数量
        if question_count < 1:
            raise ValueError("题目数量必须大于0")

        # 生成题目（根据考试类型选择对应科目的题目）
        subject_map = {
            'subject1': 'subject1',
            'subject4': 'subject4'
        }
        subject = subject_map.get(exam_type, 'subject1')

        # 检查实际可用题目数量
        available_count = db.query(Question).filter(
            Question.subject == subject
        ).count()

        if available_count < question_count:
            raise ValueError(f"题库中只有 {available_count} 道题目，无法生成 {question_count} 道题的试卷")

        # 创建考试会话
        exam_session = ExamSession(
            user_id=user_id,
            exam_type=exam_type,
            total_score=100,
            passing_score=90,
            question_count=question_count,
            time_limit=time_limit
        )
        db.add(exam_session)
        db.commit()
        db.refresh(exam_session)

        # 随机选择题目
        questions = db.query(Question).filter(
            Question.subject == subject
        ).order_by(func.random()).limit(question_count).all()

        # 关联题目到考试会话
        exam_questions = []
        question_list = []
        from app.schemas.question import Question as QuestionSchema

        for i, question in enumerate(questions):
            exam_question = ExamQuestion(
                exam_session_id=exam_session.id,
                question_id=question.id,
                question_order=i + 1,
                score=round(100 / question_count)
            )
            exam_questions.append(exam_question)
            # 转换为schema
            question_schema = QuestionSchema.model_validate(question)
            question_list.append(question_schema.model_dump())

        db.add_all(exam_questions)
        db.commit()

        return {
            "session_id": exam_session.id,
            "questions": question_list,
            "exam_info": {
                "exam_type": exam_type,
                "total_score": 100,
                "passing_score": 90,
                "question_count": question_count,
                "time_limit": time_limit,
                "start_time": exam_session.start_time
            }
        }

    @classmethod
    def get_exam_questions(
        cls,
        db: Session,
        user_id: int,
        exam_session_id: int
    ) -> dict:
        """获取考试题目列表"""
        # 验证考试会话属于当前用户
        exam_session = db.query(ExamSession).filter(
            ExamSession.id == exam_session_id,
            ExamSession.user_id == user_id
        ).first()

        if not exam_session:
            raise ValueError("Exam session not found")

        # 获取考试题目
        exam_questions = db.query(ExamQuestion).filter(
            ExamQuestion.exam_session_id == exam_session_id
        ).order_by(ExamQuestion.question_order).all()

        # 构建题目列表
        question_list = []
        from app.schemas.question import Question as QuestionSchema

        for eq in exam_questions:
            try:
                # 单独查询题目信息
                question = db.query(Question).filter(Question.id == eq.question_id).first()
                if not question:
                    continue
                question_schema = QuestionSchema.model_validate(question)
                question_list.append(question_schema.model_dump())
            except Exception as e:
                print(f"Error processing question {eq.question_id}: {str(e)}")
                continue

        return {
            "session_id": exam_session_id,
            "questions": question_list
        }

    @classmethod
    def submit_exam_answer(
        cls,
        db: Session,
        user_id: int,
        exam_session_id: int,
        question_order: int,
        user_answer: str
    ) -> dict:
        """提交考试答案"""
        # 验证考试会话属于当前用户
        exam_session = db.query(ExamSession).filter(
            ExamSession.id == exam_session_id,
            ExamSession.user_id == user_id
        ).first()

        if not exam_session:
            raise ValueError("Exam session not found")

        # 查找对应题目
        exam_question = db.query(ExamQuestion).filter(
            ExamQuestion.exam_session_id == exam_session_id,
            ExamQuestion.question_order == question_order
        ).first()

        if not exam_question:
            raise ValueError("Question not found in exam")

        # 检查答案
        question = db.query(Question).filter(
            Question.id == exam_question.question_id
        ).first()

        is_correct = cls.check_answer(question, user_answer)

        # 更新考试题目记录
        exam_question.user_answer = user_answer
        exam_question.is_correct = is_correct

        # 如果答错，添加到错题本
        if not is_correct:
            cls.add_to_wrong_questions(db, user_id, exam_question.question_id)

        db.commit()

        return {
            "question_order": question_order,
            "is_correct": is_correct,
            "correct_answer": question.correct_answer,
            "explanation": question.explanation
        }

    @classmethod
    def finish_exam(
        cls,
        db: Session,
        user_id: int,
        exam_session_id: int
    ) -> dict:
        """结束考试并计算成绩"""
        # 验证考试会话属于当前用户
        exam_session = db.query(ExamSession).filter(
            ExamSession.id == exam_session_id,
            ExamSession.user_id == user_id
        ).first()

        if not exam_session:
            raise ValueError("Exam session not found")

        # 获取所有题目
        exam_questions = db.query(ExamQuestion).filter(
            ExamQuestion.exam_session_id == exam_session_id
        ).all()
        
        # 如果没有题目记录，可能是因为没有提交任何答案
        # 这种情况下，我们需要确保考试会话有正确的状态
        if not exam_questions:
            # 直接设置默认成绩
            exam_session.user_score = 0
            exam_session.is_passed = False
            exam_session.end_time = func.now()
            
            # 计算考试时长（精确到秒）
            import datetime
            if exam_session.start_time:
                end_time = datetime.datetime.now()
                start_time = exam_session.start_time
                if isinstance(start_time, datetime.datetime):
                    duration = int((end_time - start_time).total_seconds())
                else:
                    duration = 0
            else:
                duration = 0
            
            exam_session.duration = duration
            
            db.commit()
            db.refresh(exam_session)
            
            return {
                "session_id": exam_session.id,
                "exam_type": exam_session.exam_type,
                "question_count": exam_session.question_count,
                "correct_count": 0,
                "wrong_count": exam_session.question_count,
                "user_score": 0,
                "passing_score": exam_session.passing_score,
                "is_passed": False,
                "duration": exam_session.duration,
                "start_time": exam_session.start_time,
                "end_time": exam_session.end_time
            }

        # 计算得分
        correct_count = 0
        total_score = 0

        for eq in exam_questions:
            # 处理未作答的题目（is_correct为null）
            if eq.is_correct is None:
                eq.is_correct = False
                eq.user_answer = None
            
            if eq.is_correct:
                correct_count += 1
                total_score += eq.score or 0
        
        # 提交所有题目的状态更新
        db.add_all(exam_questions)
        db.commit()
        
        # 如果没有答题记录，设置默认值
        if not exam_questions:
            correct_count = 0
            total_score = 0

        # 更新考试会话
        import datetime
        exam_session.user_score = total_score
        exam_session.is_passed = total_score >= exam_session.passing_score
        exam_session.end_time = func.now()
        
        # 计算考试时长（精确到秒）
        if exam_session.start_time:
            # 使用Python的datetime计算时间差
            end_time = datetime.datetime.now()
            start_time = exam_session.start_time
            if isinstance(start_time, datetime.datetime):
                duration = int((end_time - start_time).total_seconds())
            else:
                duration = 0
        else:
            duration = 0
        
        exam_session.duration = duration

        db.commit()
        db.refresh(exam_session)

        return {
            "session_id": exam_session.id,
            "exam_type": exam_session.exam_type,
            "question_count": exam_session.question_count,
            "correct_count": correct_count,
            "wrong_count": exam_session.question_count - correct_count,
            "user_score": total_score,
            "passing_score": exam_session.passing_score,
            "is_passed": exam_session.is_passed,
            "duration": exam_session.duration,
            "start_time": exam_session.start_time,
            "end_time": exam_session.end_time
        }

    @classmethod
    def get_exam_detail(
        cls,
        db: Session,
        user_id: int,
        exam_session_id: int
    ) -> dict:
        """获取考试详情"""
        try:
            # 验证考试会话属于当前用户
            exam_session = db.query(ExamSession).filter(
                ExamSession.id == exam_session_id,
                ExamSession.user_id == user_id
            ).first()

            if not exam_session:
                raise ValueError("Exam session not found")

            # 获取考试结果
            exam_questions = db.query(ExamQuestion).filter(
                ExamQuestion.exam_session_id == exam_session_id
            ).order_by(ExamQuestion.question_order).all()

            # 计算正确题目数量
            if exam_questions:
                correct_count = sum(1 for eq in exam_questions if eq.is_correct)
            else:
                correct_count = 0

            # 构建题目结果列表
            question_results = []
            from app.schemas.question import Question as QuestionSchema

            for eq in exam_questions:
                try:
                    # 单独查询题目信息
                    question = db.query(Question).filter(Question.id == eq.question_id).first()
                    if not question:
                        continue
                    
                    # 确保is_correct不为null
                    is_correct = eq.is_correct if eq.is_correct is not None else False
                    
                    question_schema = QuestionSchema.model_validate(question)
                    question_results.append({
                        "question": question_schema.model_dump(),
                        "user_answer": eq.user_answer,
                        "correct_answer": question.correct_answer,
                        "is_correct": is_correct,
                        "score": eq.score if eq.is_correct else 0
                    })
                except Exception as e:
                    # 跳过有问题的题目
                    print(f"Error processing question {eq.question_id}: {str(e)}")
                    continue

            result = {
                "result": {
                    "session_id": exam_session.id,
                    "exam_type": exam_session.exam_type,
                    "question_count": exam_session.question_count,
                    "correct_count": correct_count,
                    "wrong_count": exam_session.question_count - correct_count,
                    "user_score": exam_session.user_score,
                    "passing_score": exam_session.passing_score,
                    "is_passed": exam_session.is_passed,
                    "duration": exam_session.duration,
                    "start_time": exam_session.start_time,
                    "end_time": exam_session.end_time
                },
                "questions": question_results
            }

            return result
        except Exception as e:
            # 记录错误并返回基本信息
            print(f"Error in get_exam_detail: {str(e)}")
            return {
                "result": {
                    "session_id": exam_session_id,
                    "exam_type": "unknown",
                    "question_count": 0,
                    "correct_count": 0,
                    "wrong_count": 0,
                    "user_score": 0,
                    "passing_score": 90,
                    "is_passed": False,
                    "duration": 0,
                    "start_time": None,
                    "end_time": None
                },
                "questions": []
            }

    @classmethod
    def get_exam_history(
        cls,
        db: Session,
        user_id: int,
        page: int = 1,
        page_size: int = 20
    ) -> tuple[List[ExamSession], int]:
        """获取考试历史"""
        query = db.query(ExamSession).filter(
            ExamSession.user_id == user_id
        ).order_by(ExamSession.start_time.desc())

        total = query.count()
        sessions = query.offset((page - 1) * page_size).limit(page_size).all()

        return sessions, total

    @classmethod
    def delete_exam_session(
        cls,
        db: Session,
        user_id: int,
        session_id: int
    ) -> bool:
        """删除考试记录"""
        # 验证考试记录属于当前用户
        exam_session = db.query(ExamSession).filter(
            ExamSession.id == session_id,
            ExamSession.user_id == user_id
        ).first()

        if not exam_session:
            return False

        # 删除关联的考试题目
        db.query(ExamQuestion).filter(
            ExamQuestion.exam_session_id == session_id
        ).delete()

        # 删除考试记录
        db.delete(exam_session)
        db.commit()

        return True
