from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from app.core.database import get_db
from app.core.security import decode_access_token
from app.schemas.question import Question, QuestionList, QuestionCreate, QuestionUpdate, QuestionSearchResponse
from app.services.question_service import QuestionService
from app.models.user import User
from app.services.user_service import UserService
from fastapi.security import OAuth2PasswordBearer

router = APIRouter(prefix="/questions", tags=["questions"])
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


@router.get("", response_model=QuestionList)
def get_questions(
    subject: Optional[str] = Query(None, description="科目：subject1/subject4"),
    chapter: Optional[str] = Query(None, description="章节"),
    question_type: Optional[str] = Query(None, description="题型：single_choice/multiple_choice/judgment"),
    difficulty: Optional[str] = Query(None, description="难度：easy/medium/hard"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取题目列表（支持筛选和分页）"""
    questions, total = QuestionService.get_questions(
        db=db,
        subject=subject,
        chapter=chapter,
        question_type=question_type,
        difficulty=difficulty,
        page=page,
        page_size=page_size
    )

    return {
        "items": questions,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.get("/random", response_model=List[Question])
def get_random_questions(
    count: int = Query(10, ge=1, le=100, description="题目数量"),
    subject: Optional[str] = Query(None, description="科目"),
    question_type: Optional[str] = Query(None, description="题型"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """随机获取题目"""
    questions = QuestionService.get_random_questions(
        db=db,
        count=count,
        subject=subject,
        question_type=question_type
    )
    return questions


@router.get("/chapters", response_model=List[str])
def get_chapters(
    subject: Optional[str] = Query(None, description="科目"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取所有章节列表"""
    chapters = QuestionService.get_chapters(db, subject=subject)
    return chapters


@router.get("/search", response_model=QuestionSearchResponse)
def search_questions(
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    subject: Optional[str] = Query(None, description="科目：subject1/subject4"),
    chapter: Optional[str] = Query(None, description="章节"),
    question_type: Optional[str] = Query(None, description="题型：single_choice/multiple_choice/judgment"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """搜索题目（支持关键词和筛选）"""
    questions, total = QuestionService.search_questions(
        db=db,
        keyword=keyword,
        subject=subject,
        chapter=chapter,
        question_type=question_type,
        page=page,
        page_size=page_size
    )

    return {
        "questions": questions,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.get("/{question_id}", response_model=Question)
def get_question(
    question_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取单题详情"""
    question = QuestionService.get_question_by_id(db, question_id)
    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="题目不存在"
        )
    return question


@router.post("", response_model=Question)
def create_question(
    question_data: QuestionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """创建题目（预留，后续管理员功能）"""
    question = QuestionService.create_question(db, question_data)
    return question


@router.put("/{question_id}", response_model=Question)
def update_question(
    question_id: int,
    question_data: QuestionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """更新题目（预留，后续管理员功能）"""
    question = QuestionService.update_question(db, question_id, question_data)
    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="题目不存在"
        )
    return question


@router.delete("/{question_id}")
def delete_question(
    question_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """删除题目（预留，后续管理员功能）"""
    success = QuestionService.delete_question(db, question_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="题目不存在"
        )
    return {"message": "题目删除成功"}
