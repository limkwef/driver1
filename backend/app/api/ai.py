from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from app.core.database import get_db
from app.core.security import decode_access_token
from app.schemas.ai import (
    AIAnalyzeRequest, AIAnalyzeResponse,
    AIRecommendRequest, AIRecommendResponse,
    ChatMessageRequest, ChatMessageResponse,
    ChatHistoryResponse
)
from app.services.ai_service import AIService
from app.services.progress_service import ProgressService
from app.models.user import User
from app.services.user_service import UserService
from fastapi.security import OAuth2PasswordBearer

router = APIRouter(prefix="/ai", tags=["ai"])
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


@router.post("/analyze", response_model=AIAnalyzeResponse)
def analyze_user_weaknesses(
    request: AIAnalyzeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """分析用户薄弱点"""
    try:
        result = AIService.analyze_user_weaknesses(
            db=db,
            user_id=current_user.id,
            subject=request.subject
        )
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"服务器内部错误: {str(e)}"
        )


@router.post("/recommend", response_model=AIRecommendResponse)
def recommend_questions(
    request: AIRecommendRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """智能推荐题目"""
    try:
        result = AIService.recommend_questions(
            db=db,
            user_id=current_user.id,
            subject=request.subject,
            weak_chapters=request.weak_chapters,
            question_count=request.question_count
        )
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/chat", response_model=ChatMessageResponse)
def chat_with_assistant(
    request: ChatMessageRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """与AI助手聊天"""
    try:
        import uuid
        
        # 生成会话ID
        session_id = request.session_id or str(uuid.uuid4())
        
        # 调用AI服务
        result = AIService.chat_with_assistant(
            db=db,
            user_id=current_user.id,
            message=request.message,
            session_id=session_id
        )
        
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"聊天服务出错: {str(e)}"
        )


@router.get("/chat/history/{session_id}", response_model=ChatHistoryResponse)
def get_chat_history(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取聊天历史"""
    try:
        # 这里可以实现从数据库获取历史消息的逻辑
        # 暂时返回空列表
        return {
            "messages": [],
            "session_id": session_id
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取聊天历史失败: {str(e)}"
        )


@router.post("/predict")
def predict_exam_pass_rate(
    request: AIAnalyzeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """预测考试通过率"""
    try:
        result = ProgressService.predict_exam_pass_rate(
            db=db,
            user_id=current_user.id,
            subject=request.subject
        )
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"预测失败: {str(e)}"
        )


@router.post("/trend")
def get_learning_trend(
    request: AIAnalyzeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取学习趋势"""
    try:
        result = ProgressService.get_learning_trend(
            db=db,
            user_id=current_user.id,
            subject=request.subject
        )
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取趋势失败: {str(e)}"
        )


@router.post("/analyze-question")
def analyze_question(
    request: Dict[str, Any],
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """AI解析题目"""
    try:
        question_id = request.get("question_id")
        if not question_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="缺少question_id参数"
            )
        result = AIService.analyze_question(
            db=db,
            question_id=question_id,
            user_id=current_user.id
        )
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"解析题目失败: {str(e)}"
        )
