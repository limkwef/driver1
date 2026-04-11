from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import decode_access_token
from app.models.user import User
from app.services.message_service import MessageService
from app.services.user_service import UserService
from app.schemas.message import (
    MessageCreate, MessageResponse, MessageWithUserResponse,
    MessageListResponse, ConversationResponse, ConversationListResponse
)
from fastapi.security import OAuth2PasswordBearer

router = APIRouter(prefix="/messages", tags=["私信"])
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


@router.get("/conversations", response_model=ConversationListResponse)
def get_conversations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取当前用户的对话列表"""
    conversations = MessageService.get_user_conversations(db, current_user.id)
    return ConversationListResponse(
        items=conversations,
        total=len(conversations)
    )


@router.get("/conversation/{user_id}", response_model=MessageListResponse)
def get_conversation(
    user_id: int,
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取与特定用户的对话消息"""
    try:
        messages, total = MessageService.get_conversation_messages(
            db, current_user.id, user_id, page, page_size
        )
        
        # 转换为带用户信息的响应
        message_responses = []
        for message in messages:
            # 获取发送者信息
            sender = db.query(User).filter(User.id == message.sender_id).first()
            if sender:
                message_responses.append(MessageWithUserResponse(
                    id=message.id,
                    sender_id=message.sender_id,
                    sender_name=sender.username,
                    sender_avatar=sender.avatar,
                    receiver_id=message.receiver_id,
                    content=message.content,
                    is_read=message.is_read,
                    created_at=message.created_at
                ))
        
        return MessageListResponse(
            items=message_responses,
            total=total
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )


@router.post("", response_model=MessageResponse)
def send_message(
    message_data: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """发送私信"""
    try:
        message = MessageService.create_message(db, message_data, current_user.id)
        return message
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )


@router.put("/{message_id}/read", response_model=MessageResponse)
def mark_message_read(
    message_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """标记消息为已读"""
    try:
        message = MessageService.mark_message_as_read(db, message_id, current_user.id)
        return message
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )


@router.put("/conversation/{user_id}/read-all")
def mark_all_read(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """标记与特定用户的所有消息为已读"""
    try:
        updated = MessageService.mark_all_messages_as_read(db, current_user.id, user_id)
        return {"message": f"已标记 {updated} 条消息为已读"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )


@router.get("/unread/count")
def get_unread_count(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取未读消息数量"""
    count = MessageService.get_unread_message_count(db, current_user.id)
    return {"unread_count": count}
