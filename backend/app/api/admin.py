from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User as UserModel
from app.models.forum import ForumPost as ForumPostModel, ForumComment as ForumCommentModel
from app.schemas.user import User
from app.schemas.forum import ForumPost


# 请求体模型
class UserStatusUpdate(BaseModel):
    status: bool


class UserRoleUpdate(BaseModel):
    role: str

router = APIRouter(prefix="/admin", tags=["admin"])


def verify_admin(current_user: UserModel = Depends(get_current_user)):
    """验证管理员权限"""
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="权限不足，需要管理员权限")
    return current_user


@router.get("/users", response_model=List[User])
def get_users(
    skip: int = 0,
    limit: int = 100,
    status: Optional[bool] = None,
    role: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(verify_admin)
):
    """获取用户列表，支持筛选"""
    query = db.query(UserModel)
    
    # 排除当前管理员自己
    query = query.filter(UserModel.id != current_user.id)
    
    if status is not None:
        query = query.filter(UserModel.status == status)
    if role:
        query = query.filter(UserModel.role == role)
    
    users = query.offset(skip).limit(limit).all()
    return users


@router.put("/users/{user_id}/status")
def update_user_status(
    user_id: int,
    data: UserStatusUpdate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(verify_admin)
):
    """更新用户状态（启用/禁用）"""
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    # 不能修改自己的状态
    if user.id == current_user.id:
        raise HTTPException(status_code=400, detail="不能修改自己的状态")
    
    user.status = data.status
    db.commit()
    db.refresh(user)
    return {"message": "用户状态更新成功", "user": user}


@router.put("/users/{user_id}/role")
def update_user_role(
    user_id: int,
    data: UserRoleUpdate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(verify_admin)
):
    """更新用户角色"""
    if data.role not in ["user", "admin"]:
        raise HTTPException(status_code=400, detail="角色必须是 'user' 或 'admin'")
    
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    user.role = data.role
    db.commit()
    db.refresh(user)
    return {"message": "用户角色更新成功", "user": user}


@router.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(verify_admin)
):
    """删除用户"""
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    # 不能删除自己
    if user.id == current_user.id:
        raise HTTPException(status_code=400, detail="不能删除自己")
    
    db.delete(user)
    db.commit()
    return {"message": "用户删除成功"}


@router.get("/posts", response_model=List[ForumPost])
def get_posts(
    skip: int = 0,
    limit: int = 100,
    user_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(verify_admin)
):
    """获取所有帖子"""
    query = db.query(ForumPostModel)
    
    if user_id:
        query = query.filter(ForumPostModel.user_id == user_id)
    
    posts = query.offset(skip).limit(limit).all()
    return posts


@router.delete("/posts/{post_id}")
def delete_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(verify_admin)
):
    """删除帖子"""
    post = db.query(ForumPostModel).filter(ForumPostModel.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在")
    
    # 删除相关评论
    comments = db.query(ForumCommentModel).filter(ForumCommentModel.post_id == post_id).all()
    for comment in comments:
        db.delete(comment)
    
    db.delete(post)
    db.commit()
    return {"message": "帖子删除成功"}


class BatchDeleteRequest(BaseModel):
    post_ids: List[int]


@router.post("/posts/batch/delete")
def batch_delete_posts(
    data: BatchDeleteRequest,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(verify_admin)
):
    """批量删除帖子"""
    # 验证帖子是否存在
    posts = db.query(ForumPostModel).filter(ForumPostModel.id.in_(data.post_ids)).all()
    if len(posts) != len(data.post_ids):
        raise HTTPException(status_code=404, detail="部分帖子不存在")
    
    # 批量删除帖子及相关评论
    for post_id in data.post_ids:
        # 删除相关评论
        comments = db.query(ForumCommentModel).filter(ForumCommentModel.post_id == post_id).all()
        for comment in comments:
            db.delete(comment)
        
        # 删除帖子
        post = db.query(ForumPostModel).filter(ForumPostModel.id == post_id).first()
        db.delete(post)
    
    db.commit()
    return {"message": "批量删除成功"}


@router.get("/dashboard")
def get_dashboard(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(verify_admin)
):
    """管理员仪表盘数据"""
    total_users = db.query(UserModel).count()
    active_users = db.query(UserModel).filter(UserModel.status == True).count()
    admin_users = db.query(UserModel).filter(UserModel.role == "admin").count()
    total_posts = db.query(ForumPostModel).count()
    
    return {
        "total_users": total_users,
        "active_users": active_users,
        "admin_users": admin_users,
        "total_posts": total_posts
    }
