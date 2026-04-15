"""
论坛模块Schema定义
"""
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, field_validator
import json


class ContentBlockItem(BaseModel):
    """内容块项"""
    type: str = Field(..., pattern="^(text|image|video)$", description="内容块类型：text/image/video")
    content: str = Field(..., description="内容（文字、图片URL或视频URL）")
    order: int = Field(default=0, description="排序顺序")


class ForumCategoryBase(BaseModel):
    """板块基础模型"""
    name: str = Field(..., max_length=50, description="板块名称")
    description: Optional[str] = Field(None, max_length=200, description="板块描述")
    icon: Optional[str] = Field(None, max_length=50, description="板块图标")


class ForumCategoryCreate(ForumCategoryBase):
    """创建板块模型"""
    pass


class ForumCategory(ForumCategoryBase):
    """板块响应模型"""
    id: int
    post_count: int = Field(default=0, description="帖子数量")
    created_at: Optional[datetime] = Field(None, description="创建时间")

    class Config:
        from_attributes = True


class ForumPostBase(BaseModel):
    """帖子基础模型"""
    title: str = Field(..., max_length=200, description="帖子标题")
    content: str = Field(..., description="帖子内容")
    category_id: int = Field(..., description="板块ID")
    images: Optional[List[str]] = Field(None, description="图片URL列表")
    content_blocks: Optional[List[ContentBlockItem]] = Field(None, description="内容块数组")


class ForumPostCreate(ForumPostBase):
    """创建帖子模型"""
    pass


class ForumPostUpdate(BaseModel):
    """更新帖子模型"""
    title: Optional[str] = Field(None, max_length=200, description="帖子标题")
    content: Optional[str] = Field(None, description="帖子内容")
    category_id: Optional[int] = Field(None, description="板块ID")
    images: Optional[List[str]] = Field(None, description="图片URL列表")
    content_blocks: Optional[List[ContentBlockItem]] = Field(None, description="内容块数组")


class UserInfo(BaseModel):
    """用户信息模型"""
    id: int
    username: str
    avatar: Optional[str] = Field(None, description="用户头像URL")

    class Config:
        from_attributes = True


class ForumPost(ForumPostBase):
    """帖子响应模型"""
    id: int
    user_id: int
    view_count: int
    reply_count: int
    like_count: int
    created_at: datetime
    updated_at: datetime
    user: UserInfo
    category: ForumCategory
    is_read: bool = Field(default=False, description="是否已读")

    @field_validator('images', mode='before')
    @classmethod
    def parse_images(cls, v):
        """将JSON字符串转换为列表"""
        if isinstance(v, str):
            try:
                return json.loads(v)
            except:
                return []
        return v or []

    @field_validator('content', mode='before')
    @classmethod
    def parse_content(cls, v):
        """处理NULL内容，返回空字符串"""
        if v is None:
            return ''
        return v

    @field_validator('content_blocks', mode='before')
    @classmethod
    def parse_content_blocks(cls, v):
        """将JSON字符串转换为内容块列表"""
        if isinstance(v, str):
            try:
                return json.loads(v)
            except:
                return []
        return v or []

    class Config:
        from_attributes = True


class ForumPostList(ForumPost):
    """帖子列表模型"""
    pass


class ForumPostDetail(ForumPost):
    """帖子详情模型"""
    pass


class ForumCommentBase(BaseModel):
    """评论基础模型"""
    content: str = Field(..., description="评论内容")
    parent_id: Optional[int] = Field(None, description="父评论ID，null表示直接回复帖子")
    images: Optional[List[str]] = Field(None, description="图片URL列表")


class ForumCommentCreate(ForumCommentBase):
    """创建评论模型"""
    pass


class ForumComment(ForumCommentBase):
    """评论响应模型"""
    id: int
    post_id: int
    user_id: int
    like_count: int
    created_at: datetime
    user: UserInfo
    replies: List['ForumComment'] = []

    @field_validator('images', mode='before')
    @classmethod
    def parse_images(cls, v):
        """将JSON字符串转换为列表"""
        if isinstance(v, str):
            try:
                return json.loads(v)
            except:
                return []
        return v or []

    class Config:
        from_attributes = True


class ForumLikeResponse(BaseModel):
    """点赞响应模型"""
    liked: bool = Field(..., description="是否已点赞")
    like_count: int = Field(..., description="当前点赞数")


class ForumPostListResponse(BaseModel):
    """帖子列表响应模型"""
    items: List[ForumPost]
    total: int
    page: int
    page_size: int


class ForumCommentListResponse(BaseModel):
    """评论列表响应模型"""
    items: List[ForumComment]
    total: int
