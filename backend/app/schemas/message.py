from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional


class MessageCreate(BaseModel):
    """创建消息请求"""
    receiver_id: int
    content: str


class MessageResponse(BaseModel):
    """消息响应"""
    id: int
    sender_id: int
    receiver_id: int
    content: str
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True


class MessageWithUserResponse(BaseModel):
    """带用户信息的消息响应"""
    id: int
    sender_id: int
    sender_name: str
    sender_avatar: Optional[str] = None
    receiver_id: int
    content: str
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True


class ConversationResponse(BaseModel):
    """对话响应"""
    user_id: int
    user_name: str
    user_avatar: Optional[str] = None
    last_message: Optional[str] = None
    last_message_time: Optional[datetime] = None
    unread_count: int

    class Config:
        from_attributes = True


class MessageListResponse(BaseModel):
    """消息列表响应"""
    items: List[MessageWithUserResponse]
    total: int


class ConversationListResponse(BaseModel):
    """对话列表响应"""
    items: List[ConversationResponse]
    total: int
