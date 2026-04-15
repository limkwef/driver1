from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from app.core.database import get_db
from app.core.security import decode_access_token
from app.schemas.practice import (
    AnswerSubmit, AnswerResult, PracticeSessionCreate, PracticeSessionResponse,
    PracticeResult, WrongQuestionList, PracticeHistory, WrongQuestionStats,
    WrongQuestionDetail, WrongPracticeCreate, FavoriteCreate, FavoriteUpdate,
    FavoriteList, FavoriteStats, FavoritePracticeCreate, PracticeStats, PracticeHistoryList,
    ExamCreate, ExamSessionResponse, ExamQuestionAnswer, ExamResult, ExamDetail, ExamHistoryList
)
from app.services.practice_service import PracticeService
from app.models.user import User
from app.models.user_answer import PracticeSession
from app.services.user_service import UserService
from fastapi.security import OAuth2PasswordBearer

router = APIRouter(prefix="/practice", tags=["practice"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    """获取当前用户"""
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证凭证",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id = payload.get("user_id")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证凭证",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = UserService.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    return user


@router.post("/start", response_model=PracticeSessionResponse)
def start_practice(
    session_data: PracticeSessionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """开始练习（创建练习会话）"""
    try:
        result = PracticeService.create_practice_session(
            db=db,
            user_id=current_user.id,
            subject=session_data.subject,
            question_count=session_data.question_count
        )
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/submit", response_model=AnswerResult)
def submit_answer(
    answer_data: AnswerSubmit,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """提交答案"""
    try:
        result = PracticeService.submit_answer(
            db=db,
            user_id=current_user.id,
            question_id=answer_data.question_id,
            user_answer=answer_data.user_answer,
            session_id=answer_data.session_id
        )
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.get("/wrong-questions", response_model=WrongQuestionList)
def get_wrong_questions(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取错题本"""
    items, total = PracticeService.get_wrong_questions(
        db=db,
        user_id=current_user.id,
        page=page,
        page_size=page_size
    )

    return {
        "items": items,
        "total": total
    }


@router.delete("/wrong-questions/{question_id}")
def remove_wrong_question(
    question_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """从错题本移除题目"""
    success = PracticeService.remove_from_wrong_questions(
        db=db,
        user_id=current_user.id,
        question_id=question_id
    )

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="错题本中未找到该题目"
        )

    return {"message": "题目已从错题本移除"}


@router.get("/history")
def get_practice_history(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取练习历史"""
    sessions, total = PracticeService.get_practice_history(
        db=db,
        user_id=current_user.id,
        page=page,
        page_size=page_size
    )

    # 计算正确率
    result = []
    for session in sessions:
        correct_rate = 0
        if session.question_count > 0:
            correct_rate = round(session.correct_count / session.question_count * 100, 2)

        result.append({
            "id": session.id,
            "subject": session.subject,
            "question_count": session.question_count,
            "correct_count": session.correct_count,
            "correct_rate": correct_rate,
            "create_time": session.create_time
        })

    return {
        "items": result,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.get("/result/{session_id}", response_model=PracticeResult)
def get_practice_result(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取练习结果"""
    result = PracticeService.get_practice_result(
        db=db,
        session_id=session_id,
        user_id=current_user.id
    )

    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="练习记录不存在"
        )

    return result


@router.post("/wrong-practice")
def start_wrong_practice(
    practice_data: WrongPracticeCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """开始错题练习"""
    questions = PracticeService.get_wrong_questions_for_practice(
        db=db,
        user_id=current_user.id,
        subject=practice_data.subject,
        question_count=practice_data.question_count
    )

    if not questions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="暂无错题可供练习"
        )

    session = PracticeSession(
        user_id=current_user.id,
        subject=practice_data.subject,
        question_count=len(questions)
    )
    db.add(session)
    db.commit()
    db.refresh(session)

    return {
        "session_id": session.id,
        "questions": questions
    }


@router.get("/wrong-stats", response_model=WrongQuestionStats)
def get_wrong_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取错题统计"""
    return PracticeService.get_wrong_question_stats(
        db=db,
        user_id=current_user.id
    )


@router.get("/wrong-questions/{question_id}/detail", response_model=WrongQuestionDetail)
def get_wrong_question_detail(
    question_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取错题详情"""
    result = PracticeService.get_wrong_question_detail(
        db=db,
        user_id=current_user.id,
        question_id=question_id
    )

    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="错题不存在"
        )

    return result


# ==================== 收藏夹相关接口 ====================

@router.post("/favorites")
def add_favorite(
    favorite_data: FavoriteCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """添加收藏"""
    try:
        result = PracticeService.add_favorite(
            db=db,
            user_id=current_user.id,
            question_id=favorite_data.question_id,
            note=favorite_data.note
        )
        return {
            "message": "收藏成功" if result["is_new"] else "已更新收藏",
            "id": result["id"]
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.delete("/favorites/{question_id}")
def remove_favorite(
    question_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """取消收藏"""
    success = PracticeService.remove_favorite(
        db=db,
        user_id=current_user.id,
        question_id=question_id
    )

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="收藏不存在"
        )

    return {"message": "已取消收藏"}


@router.get("/favorites/{question_id}/check")
def check_favorite(
    question_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """检查是否已收藏"""
    is_favorited = PracticeService.is_favorited(
        db=db,
        user_id=current_user.id,
        question_id=question_id
    )
    return {"is_favorited": is_favorited}


@router.get("/favorites", response_model=FavoriteList)
def get_favorites(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    subject: Optional[str] = Query(None, description="科目筛选"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取收藏列表"""
    items, total = PracticeService.get_favorites(
        db=db,
        user_id=current_user.id,
        page=page,
        page_size=page_size,
        subject=subject
    )

    return {
        "items": items,
        "total": total
    }


@router.get("/favorites/stats", response_model=FavoriteStats)
def get_favorite_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取收藏统计"""
    return PracticeService.get_favorite_stats(
        db=db,
        user_id=current_user.id
    )


@router.post("/favorite-practice")
def start_favorite_practice(
    practice_data: FavoritePracticeCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """开始收藏练习"""
    questions = PracticeService.get_favorites_for_practice(
        db=db,
        user_id=current_user.id,
        subject=practice_data.subject,
        question_count=practice_data.question_count
    )

    if not questions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="暂无收藏题目可供练习"
        )

    session = PracticeSession(
        user_id=current_user.id,
        subject=practice_data.subject,
        question_count=len(questions)
    )
    db.add(session)
    db.commit()
    db.refresh(session)

    return {
        "session_id": session.id,
        "questions": questions
    }


# ==================== 练习统计相关接口 ====================

@router.get("/stats", response_model=PracticeStats)
def get_practice_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取练习统计"""
    return PracticeService.get_user_practice_stats(
        db=db,
        user_id=current_user.id
    )


@router.get("/history/list", response_model=PracticeHistoryList)
def get_practice_history_list(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取练习历史列表"""
    sessions, total = PracticeService.get_practice_history(
        db=db,
        user_id=current_user.id,
        page=page,
        page_size=page_size
    )

    result = []
    for session in sessions:
        correct_rate = 0
        if session.question_count > 0:
            correct_rate = round(session.correct_count / session.question_count * 100, 2)

        result.append({
            "id": session.id,
            "subject": session.subject,
            "question_count": session.question_count,
            "correct_count": session.correct_count,
            "correct_rate": correct_rate,
            "create_time": session.create_time
        })

    return {
        "items": result,
        "total": total
    }


@router.delete("/history/{session_id}")
def delete_practice_history(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除练习记录"""
    success = PracticeService.delete_practice_session(
        db=db,
        session_id=session_id,
        user_id=current_user.id
    )

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="练习记录不存在"
        )

    return {"message": "删除成功"}


@router.post("/history/batch-delete")
def batch_delete_practice_history(
    request: dict,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """批量删除练习记录"""
    ids = request.get("ids", [])
    if not ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="缺少要删除的记录ID"
        )

    success = PracticeService.batch_delete_practice_sessions(
        db=db,
        session_ids=ids,
        user_id=current_user.id
    )

    return {"message": f"成功删除 {success} 条记录"}


@router.get("/last-practice-time")
def get_last_practice_time(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户最后一次练习的时间"""
    last_practice_time = PracticeService.get_last_practice_time(
        db=db,
        user_id=current_user.id
    )
    
    return {"last_practice_time": last_practice_time}


@router.get("/last-exam-time")
def get_last_exam_time(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户最后一次考试的时间"""
    last_exam_time = PracticeService.get_last_exam_time(
        db=db,
        user_id=current_user.id
    )
    
    return {"last_exam_time": last_exam_time}


@router.delete("/exam/{session_id}")
def delete_exam_session(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除考试记录"""
    success = PracticeService.delete_exam_session(
        db=db,
        session_id=session_id,
        user_id=current_user.id
    )

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="考试记录不存在"
        )

    return {"message": "删除成功"}


# ==================== 模拟考试相关接口 ====================

@router.post("/exam/start", response_model=ExamSessionResponse)
def start_exam(
    exam_data: ExamCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """开始模拟考试"""
    try:
        result = PracticeService.start_exam(
            db=db,
            user_id=current_user.id,
            exam_type=exam_data.exam_type,
            question_count=exam_data.question_count,
            time_limit=exam_data.time_limit
        )
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/exam/{exam_session_id}/questions")
def get_exam_questions(
    exam_session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取考试题目列表"""
    try:
        result = PracticeService.get_exam_questions(
            db=db,
            user_id=current_user.id,
            exam_session_id=exam_session_id
        )
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.post("/exam/submit")
def submit_exam_answer(
    answer_data: ExamQuestionAnswer,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """提交考试答案"""
    try:
        result = PracticeService.submit_exam_answer(
            db=db,
            user_id=current_user.id,
            exam_session_id=answer_data.exam_session_id,
            question_order=answer_data.question_order,
            user_answer=answer_data.user_answer
        )
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.post("/exam/finish/{exam_session_id}", response_model=ExamResult)
def finish_exam(
    exam_session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """结束考试"""
    try:
        result = PracticeService.finish_exam(
            db=db,
            user_id=current_user.id,
            exam_session_id=exam_session_id
        )
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.get("/exam/{exam_session_id}/detail", response_model=ExamDetail)
def get_exam_detail(
    exam_session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取考试详情"""
    try:
        result = PracticeService.get_exam_detail(
            db=db,
            user_id=current_user.id,
            exam_session_id=exam_session_id
        )
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.get("/exam/history", response_model=ExamHistoryList)
def get_exam_history(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取考试历史"""
    sessions, total = PracticeService.get_exam_history(
        db=db,
        user_id=current_user.id,
        page=page,
        page_size=page_size
    )

    result = []
    for session in sessions:
        result.append({
            "id": session.id,
            "exam_type": session.exam_type,
            "question_count": session.question_count,
            "user_score": session.user_score,
            "passing_score": session.passing_score,
            "is_passed": session.is_passed,
            "duration": session.duration,
            "start_time": session.start_time
        })

    return {
        "items": result,
        "total": total
    }
