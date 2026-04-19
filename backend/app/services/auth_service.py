from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_
import base64
from Crypto.Cipher import AES

from app.models.user import User
from app.schemas.user import UserCreate, UserLogin, UserLoginEncrypted
from app.core.security import verify_password, get_password_hash
from app.services.rsa_service import RSAService


class AuthService:
    """认证服务类"""
    
    @staticmethod
    def register(db: Session, user_data: UserCreate) -> User:
        """用户注册"""
        # 检查用户名是否已存在
        existing_user = db.query(User).filter(User.username == user_data.username).first()
        if existing_user:
            raise ValueError("用户名已存在")
        
        # 检查邮箱是否已存在
        if user_data.email:
            existing_email = db.query(User).filter(User.email == user_data.email).first()
            if existing_email:
                raise ValueError("邮箱已被注册")
        
        # 创建新用户
        hashed_password = get_password_hash(user_data.password)
        db_user = User(
            username=user_data.username,
            password=hashed_password,
            name=user_data.name,
            email=user_data.email,
            phone=user_data.phone
        )
        
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        
        return db_user
    
    @staticmethod
    def login(db: Session, user_data: UserLogin) -> Optional[User]:
        """用户登录"""
        # 查找用户（支持邮箱或用户名）
        user = db.query(User).filter(
            or_(
                User.username == user_data.username,
                User.email == user_data.username
            )
        ).first()
        
        if not user:
            return None
        
        # 检查用户状态
        if not user.status:
            raise ValueError("用户账号已被禁用")
        
        # 验证密码
        password_valid = verify_password(user_data.password, user.password)
        
        if not password_valid:
            return None
        
        return user
    
    @staticmethod
    def login_encrypted(db: Session, user_data: UserLoginEncrypted) -> Optional[User]:
        """加密登录"""
        # 查找用户（支持邮箱或用户名）
        user = db.query(User).filter(
            or_(
                User.username == user_data.username,
                User.email == user_data.username
            )
        ).first()
        
        if not user:
            return None
        
        # 检查用户状态
        if not user.status:
            raise ValueError("用户账号已被禁用")
        
        try:
            # 解密AES密钥
            rsa_service = RSAService()
            decrypted_aes_key = rsa_service.decrypt(user_data.encrypted_aes_key)
            
            # 解码AES密钥和IV
            aes_key = base64.b64decode(decrypted_aes_key)
            iv = base64.b64decode(user_data.iv)
            
            # 解密密码
            encrypted_password = base64.b64decode(user_data.encrypted_password)
            cipher = AES.new(aes_key, AES.MODE_GCM, iv)
            decrypted_password = cipher.decrypt_and_verify(encrypted_password[:-16], encrypted_password[-16:]).decode('utf-8')
            
            # 验证密码
            password_valid = verify_password(decrypted_password, user.password)
            
            if not password_valid:
                return None
            
            return user
        except Exception as e:
            print(f"加密登录错误: {e}")
            return None
    
    @staticmethod
    def get_public_key() -> str:
        """获取RSA公钥"""
        rsa_service = RSAService()
        return rsa_service.get_public_key_pem()
