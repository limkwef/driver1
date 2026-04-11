from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import create_access_token
from app.core.config import settings
from app.schemas.user import UserCreate, User, Token, UserLogin, UserLoginEncrypted
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["authentication"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


@router.post("/register", response_model=User, status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """用户注册"""
    try:
        user = AuthService.register(db, user_data)
        return user
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """用户登录"""
    user_data = UserLogin(username=form_data.username, password=form_data.password)
    
    try:
        user = AuthService.login(db, user_data)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="用户名或密码错误",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": user.username, "user_id": user.id},
            expires_delta=access_token_expires
        )
        
        return {"access_token": access_token, "token_type": "bearer"}
    except ValueError as e:
        if "已被禁用" in str(e):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="你已被封禁，请联系管理员",
                headers={"WWW-Authenticate": "Bearer"},
            )
        raise


@router.get("/public-key")
def get_public_key():
    """获取RSA公钥"""
    public_key = AuthService.get_public_key()
    return {"public_key": public_key}


@router.post("/login/encrypted", response_model=Token)
def login_encrypted(user_data: UserLoginEncrypted, db: Session = Depends(get_db)):
    """加密登录"""
    # 验证时间戳（5分钟内有效）
    import time
    current_time = int(time.time() * 1000)
    if abs(current_time - user_data.timestamp) > 5 * 60 * 1000:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="请求已过期",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    try:
        user = AuthService.login_encrypted(db, user_data)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="用户名或密码错误",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": user.username, "user_id": user.id},
            expires_delta=access_token_expires
        )
        
        return {"access_token": access_token, "token_type": "bearer"}
    except ValueError as e:
        if "已被禁用" in str(e):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="你已被封禁，请联系管理员",
                headers={"WWW-Authenticate": "Bearer"},
            )
        raise
