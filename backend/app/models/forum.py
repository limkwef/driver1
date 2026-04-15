from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Boolean, UniqueConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship, backref
from app.core.database import Base
from app.models.user import User


class ForumCategory(Base):
    """板块分类表"""
    __tablename__ = "forum_categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False, unique=True)
    description = Column(Text, nullable=True)
    sort_order = Column(Integer, default=0)

    # 关系
    posts = relationship("ForumPost", back_populates="category")


class ContentBlock:
    """内容块类型定义"""
    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"


class ForumPost(Base):
    """帖子表"""
    __tablename__ = "forum_posts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    category_id = Column(Integer, ForeignKey("forum_categories.id"), nullable=False)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=True)  # 保留兼容旧数据
    images = Column(Text, nullable=True)  # 保留兼容旧数据
    content_blocks = Column(Text, nullable=True)  # 新字段：内容块数组JSON
    view_count = Column(Integer, default=0)
    reply_count = Column(Integer, default=0)
    like_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # 关系
    user = relationship(User, backref="forum_posts")
    category = relationship(ForumCategory, back_populates="posts")
    comments = relationship("ForumComment", back_populates="post", cascade="all, delete-orphan")
    read_by_users = relationship("UserReadPost", back_populates="post", cascade="all, delete-orphan")


class ForumComment(Base):
    """评论表"""
    __tablename__ = "forum_comments"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("forum_posts.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    parent_id = Column(Integer, ForeignKey("forum_comments.id"), nullable=True)
    content = Column(Text, nullable=False)
    images = Column(Text, nullable=True)  # 存储图片URL列表，JSON格式
    like_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # 关系
    user = relationship(User, backref="forum_comments")
    post = relationship(ForumPost, back_populates="comments")
    parent = relationship("ForumComment", remote_side=[id], backref=backref("replies", cascade="all, delete-orphan"))


class ForumLike(Base):
    """点赞表"""
    __tablename__ = "forum_likes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    target_type = Column(String(20), nullable=False)  # post/comment
    target_id = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # 关系
    user = relationship("User", backref="forum_likes")


class UserReadPost(Base):
    """用户已读文章表"""
    __tablename__ = "user_read_posts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    post_id = Column(Integer, ForeignKey("forum_posts.id"), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # 关系
    user = relationship("User", backref="read_posts")
    post = relationship("ForumPost", back_populates="read_by_users")

    # 唯一约束：同一用户不能重复标记同一篇文章为已读
    __table_args__ = (
        UniqueConstraint('user_id', 'post_id', name='uq_user_post_read'),
    )


class UserFollow(Base):
    """用户关注表"""
    __tablename__ = "user_follows"

    id = Column(Integer, primary_key=True, index=True)
    follower_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    following_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # 关系
    follower = relationship("User", foreign_keys=[follower_id], backref="following_users")
    following = relationship("User", foreign_keys=[following_id], backref="followers")

    # 唯一约束：同一用户不能重复关注同一用户
    __table_args__ = (
        UniqueConstraint('follower_id', 'following_id', name='uq_user_follow'),
    )
