from typing import Optional
from sqlalchemy.orm import Session
import os
import shutil
from pathlib import Path

from app.models.user import User
from app.schemas.user import UserUpdate, PasswordChange
from app.core.security import verify_password, get_password_hash


class UserService:
    """用户服务类"""
    
    AVATAR_DIR = "static/avatars"
    
    @classmethod
    def get_user_by_id(cls, db: Session, user_id: int) -> Optional[User]:
        """根据ID获取用户"""
        return db.query(User).filter(User.id == user_id).first()
    
    @classmethod
    def get_user_by_username(cls, db: Session, username: str) -> Optional[User]:
        """根据用户名获取用户"""
        return db.query(User).filter(User.username == username).first()
    
    @classmethod
    def update_user(cls, db: Session, user_id: int, user_data: UserUpdate) -> User:
        """更新用户信息"""
        user = cls.get_user_by_id(db, user_id)
        if not user:
            raise ValueError("用户不存在")
        
        update_data = user_data.model_dump(exclude_unset=True)
        
        if "email" in update_data and update_data["email"]:
            existing_user = db.query(User).filter(
                User.email == update_data["email"],
                User.id != user_id
            ).first()
            if existing_user:
                raise ValueError("邮箱已被注册")
        
        for field, value in update_data.items():
            if field == "password" and value:
                setattr(user, field, get_password_hash(value))
            else:
                setattr(user, field, value)
        
        db.commit()
        db.refresh(user)
        return user
    
    @classmethod
    def change_password(cls, db: Session, user_id: int, password_data: PasswordChange) -> User:
        """修改密码"""
        user = cls.get_user_by_id(db, user_id)
        if not user:
            raise ValueError("用户不存在")
        
        if not verify_password(password_data.old_password, user.password):
            raise ValueError("原密码错误")
        
        user.password = get_password_hash(password_data.new_password)
        db.commit()
        db.refresh(user)
        return user
    
    @classmethod
    def upload_avatar(cls, db: Session, user_id: int, file) -> User:
        """上传头像"""
        try:
            user = cls.get_user_by_id(db, user_id)
            if not user:
                raise ValueError("用户不存在")
            
            os.makedirs(cls.AVATAR_DIR, exist_ok=True)
            
            filename = f"{user_id}_{file.filename}"
            file_path = os.path.join(cls.AVATAR_DIR, filename)
            
            with open(file_path, "wb") as buffer:
                if hasattr(file, 'file'):
                    shutil.copyfileobj(file.file, buffer)
                elif hasattr(file, 'read'):
                    buffer.write(file.read())
                else:
                    raise ValueError("无效的文件对象")
            
            user.avatar = f"/static/avatars/{filename}"
            db.commit()
            db.refresh(user)
            return user
        except Exception as e:
            print(f"上传头像错误: {e}")
            import traceback
            traceback.print_exc()
            raise
