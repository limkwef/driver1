from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.models.notification import Notification
from app.schemas.notification import NotificationCreate


class NotificationService:
    """通知服务类"""

    @classmethod
    def create_notification(cls, db: Session, notification_data: NotificationCreate) -> Notification:
        """创建通知"""
        notification = Notification(
            user_id=notification_data.user_id,
            type=notification_data.type,
            title=notification_data.title,
            content=notification_data.content,
            related_id=notification_data.related_id,
            related_type=notification_data.related_type
        )
        db.add(notification)
        db.commit()
        db.refresh(notification)
        return notification

    @classmethod
    def get_user_notifications(cls, db: Session, user_id: int, page: int = 1, page_size: int = 20) -> tuple[List[Notification], int, int]:
        """获取用户通知列表"""
        query = db.query(Notification).filter(Notification.user_id == user_id)
        
        total = query.count()
        unread_count = query.filter(Notification.is_read == False).count()
        
        notifications = query.order_by(desc(Notification.created_at)) \
            .offset((page - 1) * page_size) \
            .limit(page_size) \
            .all()
        
        return notifications, total, unread_count

    @classmethod
    def get_notification(cls, db: Session, notification_id: int, user_id: int) -> Optional[Notification]:
        """获取单个通知"""
        return db.query(Notification).filter(
            Notification.id == notification_id,
            Notification.user_id == user_id
        ).first()

    @classmethod
    def mark_as_read(cls, db: Session, notification_id: int, user_id: int) -> bool:
        """标记通知为已读"""
        notification = cls.get_notification(db, notification_id, user_id)
        if notification and not notification.is_read:
            notification.is_read = True
            db.commit()
            return True
        return False

    @classmethod
    def mark_all_as_read(cls, db: Session, user_id: int) -> int:
        """标记所有通知为已读"""
        notifications = db.query(Notification).filter(
            Notification.user_id == user_id,
            Notification.is_read == False
        ).all()
        
        count = 0
        for notification in notifications:
            notification.is_read = True
            count += 1
        
        db.commit()
        return count

    @classmethod
    def delete_notification(cls, db: Session, notification_id: int, user_id: int) -> bool:
        """删除通知"""
        notification = cls.get_notification(db, notification_id, user_id)
        if notification:
            db.delete(notification)
            db.commit()
            return True
        return False

    @classmethod
    def get_unread_count(cls, db: Session, user_id: int) -> int:
        """获取未读通知数量"""
        return db.query(Notification).filter(
            Notification.user_id == user_id,
            Notification.is_read == False
        ).count()

    @classmethod
    def create_comment_notification(cls, db: Session, user_id: int, post_id: int, post_title: str, commenter_name: str):
        """创建评论通知"""
        from app.schemas.notification import NotificationCreate
        notification_data = NotificationCreate(
            user_id=user_id,
            type="comment",
            title=f"{commenter_name} 评论了你的帖子",
            content=f"你的帖子《{post_title}》收到了新评论",
            related_id=post_id,
            related_type="post"
        )
        return cls.create_notification(db, notification_data)

    @classmethod
    def create_like_notification(cls, db: Session, user_id: int, post_id: int, post_title: str, liker_name: str):
        """创建点赞通知"""
        from app.schemas.notification import NotificationCreate
        notification_data = NotificationCreate(
            user_id=user_id,
            type="like",
            title=f"{liker_name} 赞了你的帖子",
            content=f"你的帖子《{post_title}》收到了新点赞",
            related_id=post_id,
            related_type="post"
        )
        return cls.create_notification(db, notification_data)

    @classmethod
    def create_follow_notification(cls, db: Session, user_id: int, follower_name: str):
        """创建关注通知"""
        from app.schemas.notification import NotificationCreate
        notification_data = NotificationCreate(
            user_id=user_id,
            type="follow",
            title=f"{follower_name} 关注了你",
            content="你有新的粉丝",
            related_type="user"
        )
        return cls.create_notification(db, notification_data)

    @classmethod
    def create_reply_notification(cls, db: Session, user_id: int, comment_id: int, post_title: str, replier_name: str):
        """创建回复通知"""
        from app.schemas.notification import NotificationCreate
        notification_data = NotificationCreate(
            user_id=user_id,
            type="reply",
            title=f"{replier_name} 回复了你的评论",
            content=f"在帖子《{post_title}》中收到了新回复",
            related_id=comment_id,
            related_type="comment"
        )
        return cls.create_notification(db, notification_data)
