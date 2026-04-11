from typing import List, Tuple, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc, and_, or_
from app.models.message import Message
from app.models.user import User
from app.models.forum import UserFollow
from app.schemas.message import MessageCreate


class MessageService:
    """私信服务类"""

    @classmethod
    def create_message(cls, db: Session, message_data: MessageCreate, sender_id: int) -> Message:
        """创建消息"""
        # 检查是否是相互关注的关系
        if not cls.is_mutual_following(db, sender_id, message_data.receiver_id):
            raise ValueError("只有相互关注的用户才能发送私信")

        message = Message(
            sender_id=sender_id,
            receiver_id=message_data.receiver_id,
            content=message_data.content
        )
        db.add(message)
        db.commit()
        db.refresh(message)
        return message

    @classmethod
    def get_user_conversations(cls, db: Session, user_id: int) -> List[dict]:
        """获取用户的对话列表"""
        # 查询与用户相关的所有消息
        messages = db.query(Message).filter(
            or_(
                Message.sender_id == user_id,
                Message.receiver_id == user_id
            )
        ).order_by(desc(Message.created_at)).all()

        # 整理对话列表
        conversations = {}
        for message in messages:
            # 确定对话的对方用户ID
            other_user_id = message.receiver_id if message.sender_id == user_id else message.sender_id
            
            if other_user_id not in conversations:
                # 获取对方用户信息
                other_user = db.query(User).filter(User.id == other_user_id).first()
                if not other_user:
                    continue
                
                # 计算未读消息数量
                unread_count = db.query(Message).filter(
                    and_(
                        Message.sender_id == other_user_id,
                        Message.receiver_id == user_id,
                        Message.is_read == False
                    )
                ).count()

                conversations[other_user_id] = {
                    "user_id": other_user_id,
                    "user_name": other_user.username,
                    "user_avatar": other_user.avatar,
                    "last_message": message.content,
                    "last_message_time": message.created_at,
                    "unread_count": unread_count
                }

        return list(conversations.values())

    @classmethod
    def get_conversation_messages(cls, db: Session, user_id: int, other_user_id: int, page: int = 1, page_size: int = 20) -> Tuple[List[Message], int]:
        """获取与特定用户的对话消息"""
        # 检查是否是相互关注的关系
        if not cls.is_mutual_following(db, user_id, other_user_id):
            raise ValueError("只有相互关注的用户才能查看对话")

        # 查询两个用户之间的所有消息
        query = db.query(Message).filter(
            or_(
                and_(
                    Message.sender_id == user_id,
                    Message.receiver_id == other_user_id
                ),
                and_(
                    Message.sender_id == other_user_id,
                    Message.receiver_id == user_id
                )
            )
        )

        total = query.count()
        messages = query.order_by(desc(Message.created_at)) \
            .offset((page - 1) * page_size) \
            .limit(page_size) \
            .all()

        # 标记对方发送的消息为已读
        db.query(Message).filter(
            and_(
                Message.sender_id == other_user_id,
                Message.receiver_id == user_id,
                Message.is_read == False
            )
        ).update({"is_read": True})
        db.commit()

        return messages, total

    @classmethod
    def mark_message_as_read(cls, db: Session, message_id: int, user_id: int) -> Message:
        """标记消息为已读"""
        message = db.query(Message).filter(
            and_(
                Message.id == message_id,
                Message.receiver_id == user_id
            )
        ).first()

        if not message:
            raise ValueError("消息不存在或无权操作")

        message.is_read = True
        db.commit()
        db.refresh(message)
        return message

    @classmethod
    def mark_all_messages_as_read(cls, db: Session, user_id: int, other_user_id: int) -> int:
        """标记与特定用户的所有消息为已读"""
        # 检查是否是相互关注的关系
        if not cls.is_mutual_following(db, user_id, other_user_id):
            raise ValueError("只有相互关注的用户才能操作")

        updated = db.query(Message).filter(
            and_(
                Message.sender_id == other_user_id,
                Message.receiver_id == user_id,
                Message.is_read == False
            )
        ).update({"is_read": True})
        db.commit()

        return updated

    @classmethod
    def is_mutual_following(cls, db: Session, user1_id: int, user2_id: int) -> bool:
        """检查两个用户是否相互关注"""
        # 检查user1是否关注user2
        follow1 = db.query(UserFollow).filter(
            and_(
                UserFollow.follower_id == user1_id,
                UserFollow.following_id == user2_id
            )
        ).first()

        # 检查user2是否关注user1
        follow2 = db.query(UserFollow).filter(
            and_(
                UserFollow.follower_id == user2_id,
                UserFollow.following_id == user1_id
            )
        ).first()

        return bool(follow1 and follow2)

    @classmethod
    def get_unread_message_count(cls, db: Session, user_id: int) -> int:
        """获取用户未读消息数量"""
        return db.query(Message).filter(
            and_(
                Message.receiver_id == user_id,
                Message.is_read == False
            )
        ).count()
