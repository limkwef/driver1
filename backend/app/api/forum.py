from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query, status, UploadFile, File
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import decode_access_token
from app.models.user import User
from app.services.forum_service import ForumService
from app.services.user_service import UserService
from app.schemas.forum import (
    ForumCategory, ForumPost, ForumPostCreate, ForumPostUpdate, 
    ForumComment, ForumCommentCreate, ForumLikeResponse, 
    ForumPostListResponse, ForumCommentListResponse
)
from fastapi.security import OAuth2PasswordBearer
import os
import uuid
from datetime import datetime

router = APIRouter(prefix="/forum", tags=["forum"])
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


def get_optional_user(token: Optional[str] = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> Optional[User]:
    """获取当前用户（可选）"""
    if not token:
        return None
    
    payload = decode_access_token(token)
    if not payload:
        return None

    user_id = payload.get("user_id")
    if user_id is None:
        return None

    user = UserService.get_user_by_id(db, user_id)
    return user


@router.get("/categories", response_model=list[ForumCategory])
def get_categories(db: Session = Depends(get_db)):
    """获取板块列表"""
    categories = ForumService.get_categories(db)
    return categories


@router.get("/recommended")
def get_recommended_posts(
    limit: int = Query(5, ge=1, le=10, description="推荐文章数量"),
    db: Session = Depends(get_db)
):
    """获取推荐文章列表（轮播图）"""
    recommended = ForumService.get_recommended_posts(db, limit)
    return recommended


@router.get("/posts", response_model=ForumPostListResponse)
def get_posts(
    category_id: Optional[int] = Query(None, description="板块ID"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db)
):
    """获取帖子列表"""
    user_id = current_user.id if current_user else None
    posts, total = ForumService.get_posts(db, category_id, search, page, page_size, user_id)
    return {
        "items": posts,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.get("/posts/{post_id}", response_model=ForumPost)
def get_post(
    post_id: int,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db)
):
    """获取帖子详情"""
    user_id = current_user.id if current_user else None
    post = ForumService.get_post_by_id(db, post_id, user_id)
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在")
    return post


@router.post("/posts", response_model=ForumPost)
def create_post(
    post_data: ForumPostCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """发布帖子"""
    post = ForumService.create_post(db, current_user.id, post_data)
    return post


@router.put("/posts/{post_id}", response_model=ForumPost)
def update_post(
    post_id: int,
    post_data: ForumPostUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """编辑帖子"""
    post = ForumService.update_post(db, post_id, current_user.id, post_data)
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在或无权限")
    return post


@router.delete("/posts/{post_id}")
def delete_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除帖子"""
    success = ForumService.delete_post(db, post_id, current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="帖子不存在或无权限")
    return {"message": "帖子删除成功"}


@router.post("/posts/{post_id}/like", response_model=ForumLikeResponse)
def like_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """点赞/取消点赞帖子"""
    liked, like_count = ForumService.toggle_like(db, current_user.id, "post", post_id)
    return {
        "liked": liked,
        "like_count": like_count
    }


@router.post("/posts/{post_id}/read")
def mark_post_as_read(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """标记帖子为已读"""
    success = ForumService.mark_post_as_read(db, current_user.id, post_id)
    return {
        "success": success,
        "message": "标记成功" if success else "帖子已读"
    }


@router.post("/posts/{post_id}/reorder")
def reorder_content_blocks(
    post_id: int,
    block_orders: List[dict],
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """重新排序内容块"""
    post = ForumService.reorder_content_blocks(db, post_id, current_user.id, block_orders)
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在或无权限")
    return {"message": "内容块排序更新成功", "content_blocks": post.content_blocks}


@router.get("/posts/{post_id}/comments", response_model=ForumCommentListResponse)
def get_comments(post_id: int, db: Session = Depends(get_db)):
    """获取帖子的评论列表"""
    comments = ForumService.get_comments(db, post_id)
    return {
        "items": comments,
        "total": len(comments)
    }


@router.post("/posts/{post_id}/comments", response_model=ForumComment)
def create_comment(
    post_id: int,
    comment_data: ForumCommentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """发表评论"""
    comment = ForumService.create_comment(db, current_user.id, post_id, comment_data)
    return comment


@router.delete("/comments/{comment_id}")
def delete_comment(
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除评论"""
    success = ForumService.delete_comment(db, comment_id, current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="评论不存在或无权限")
    return {"message": "评论删除成功"}


@router.post("/comments/{comment_id}/like", response_model=ForumLikeResponse)
def like_comment(
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """点赞/取消点赞评论"""
    liked, like_count = ForumService.toggle_like(db, current_user.id, "comment", comment_id)
    return {
        "liked": liked,
        "like_count": like_count
    }


@router.get("/my/posts", response_model=ForumPostListResponse)
def get_my_posts(
    search: Optional[str] = Query(None, description="搜索关键词"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取我发布的帖子"""
    posts, total = ForumService.get_user_posts(db, current_user.id, search, page, page_size)
    return {
        "items": posts,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.get("/users/{user_id}/posts", response_model=ForumPostListResponse)
def get_user_posts(
    user_id: int,
    search: Optional[str] = Query(None, description="搜索关键词"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db)
):
    """获取指定用户的帖子"""
    posts, total = ForumService.get_user_posts(db, user_id, search, page, page_size)
    return {
        "items": posts,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.get("/my/comments", response_model=list[ForumComment])
def get_my_comments(
    search: Optional[str] = Query(None, description="搜索关键词"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取我发布的评论"""
    comments, total = ForumService.get_user_comments(db, current_user.id, search, page, page_size)
    return comments


@router.post("/users/{user_id}/follow")
def follow_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """关注/取消关注用户"""
    if user_id == current_user.id:
        raise HTTPException(status_code=400, detail="不能关注自己")
    
    following = ForumService.toggle_follow(db, current_user.id, user_id)
    return {
        "following": following,
        "message": "关注成功" if following else "取消关注成功"
    }


@router.get("/my/following")
def get_my_following(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取我的关注列表"""
    users = ForumService.get_following_users(db, current_user.id)
    return users

@router.get("/my/followers")
def get_my_followers(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取我的粉丝列表"""
    users = ForumService.get_follower_users(db, current_user.id)
    return users

@router.get("/my/following/posts", response_model=ForumPostListResponse)
def get_following_posts(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取关注用户的帖子列表"""
    posts, total = ForumService.get_following_posts(db, current_user.id, page, page_size)
    return {
        "items": posts,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    """上传文件（图片/视频）"""
    # 验证文件类型
    allowed_image_extensions = {"jpg", "jpeg", "png", "gif", "webp"}
    allowed_video_extensions = {"mp4", "mov", "avi", "wmv", "flv", "mkv"}
    allowed_extensions = allowed_image_extensions.union(allowed_video_extensions)
    
    file_extension = file.filename.split(".")[-1].lower()
    
    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="只允许上传图片文件 (jpg, jpeg, png, gif, webp) 和视频文件 (mp4, mov, avi, wmv, flv, mkv)"
        )
    
    # 验证文件大小
    content = await file.read()
    file_size = len(content)
    
    if file_extension in allowed_image_extensions and file_size > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="图片文件大小不能超过10MB"
        )
    elif file_extension in allowed_video_extensions and file_size > 50 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="视频文件大小不能超过50MB"
        )
    
    # 确定存储目录
    if file_extension in allowed_image_extensions:
        upload_dir = os.path.join("static", "images")
        file_url_prefix = "/static/images/"
    else:
        upload_dir = os.path.join("static", "videos")
        file_url_prefix = "/static/videos/"
    
    # 确保目录存在
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)
    
    # 生成唯一文件名
    unique_id = str(uuid.uuid4())
    timestamp = datetime.now().strftime("%Y%m%d")
    filename = f"{timestamp}_{unique_id}.{file_extension}"
    
    # 保存文件
    file_path = os.path.join(upload_dir, filename)
    with open(file_path, "wb") as f:
        f.write(content)
    
    # 返回文件URL
    file_url = f"{file_url_prefix}{filename}"
    
    return {
        "filename": filename,
        "url": file_url,
        "size": file_size,
        "type": "video" if file_extension in allowed_video_extensions else "image"
    }


@router.post("/upload/multiple")
async def upload_multiple_files(
    files: List[UploadFile] = File(...),
    current_user: User = Depends(get_current_user)
):
    """批量上传文件（图片/视频）"""
    results = []
    
    for file in files:
        # 验证文件类型
        allowed_image_extensions = {"jpg", "jpeg", "png", "gif", "webp"}
        allowed_video_extensions = {"mp4", "mov", "avi", "wmv", "flv", "mkv"}
        allowed_extensions = allowed_image_extensions.union(allowed_video_extensions)
        file_extension = file.filename.split(".")[-1].lower()
        
        if file_extension not in allowed_extensions:
            continue
        
        # 验证文件大小
        content = await file.read()
        file_size = len(content)
        
        if file_extension in allowed_image_extensions and file_size > 10 * 1024 * 1024:
            continue
        elif file_extension in allowed_video_extensions and file_size > 50 * 1024 * 1024:
            continue
        
        # 确定存储目录
        if file_extension in allowed_image_extensions:
            upload_dir = os.path.join("static", "images")
            file_url_prefix = "/static/images/"
        else:
            upload_dir = os.path.join("static", "videos")
            file_url_prefix = "/static/videos/"
        
        # 确保目录存在
        if not os.path.exists(upload_dir):
            os.makedirs(upload_dir)
        
        # 生成唯一文件名
        unique_id = str(uuid.uuid4())
        timestamp = datetime.now().strftime("%Y%m%d")
        filename = f"{timestamp}_{unique_id}.{file_extension}"
        
        # 保存文件
        file_path = os.path.join(upload_dir, filename)
        with open(file_path, "wb") as f:
            f.write(content)
        
        # 添加到结果
        file_url = f"{file_url_prefix}{filename}"
        results.append({
            "filename": filename,
            "url": file_url,
            "size": file_size,
            "type": "video" if file_extension in allowed_video_extensions else "image"
        })
    
    return {
        "files": results,
        "count": len(results)
    }
