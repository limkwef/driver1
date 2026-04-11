from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


class UserBase(BaseModel):
    """用户基础模型"""
    username: str = Field(..., min_length=3, max_length=50)
    name: Optional[str] = Field(None, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=20)
    avatar: Optional[str] = None


class UserCreate(UserBase):
    """用户创建模型"""
    password: str = Field(..., min_length=6)


class UserLogin(BaseModel):
    """用户登录模型"""
    username: str
    password: str


class UserLoginEncrypted(BaseModel):
    """加密登录模型"""
    username: str
    encrypted_password: str
    encrypted_aes_key: str
    iv: str
    timestamp: int
    nonce: str


class UserUpdate(BaseModel):
    """用户更新模型"""
    name: Optional[str] = Field(None, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=20)
    password: Optional[str] = Field(None, min_length=6)


class UserInDB(UserBase):
    """数据库中的用户模型"""
    id: int
    role: str
    status: bool
    create_time: datetime
    update_time: datetime
    
    class Config:
        from_attributes = True


class User(UserInDB):
    """用户响应模型"""
    pass


class Token(BaseModel):
    """令牌模型"""
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """令牌数据模型"""
    user_id: Optional[int] = None
    username: Optional[str] = None


class PasswordChange(BaseModel):
    """密码修改模型"""
    old_password: str = Field(..., min_length=6)
    new_password: str = Field(..., min_length=6)
