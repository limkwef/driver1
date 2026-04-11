from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class Notification(Base):
    """通知模型"""
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    type = Column(String(50), nullable=False)  # 通知类型：comment, like, follow, reply
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=True)
    related_id = Column(Integer, nullable=True)  # 关联ID（帖子ID、评论ID等）
    related_type = Column(String(50), nullable=True)  # 关联类型：post, comment
    is_read = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # 关联关系
    user = relationship("User", back_populates="notifications")
