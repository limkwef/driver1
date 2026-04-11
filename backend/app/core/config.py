from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """应用配置类"""
    # 应用配置
    APP_NAME: str = "AI Exam System"
    DEBUG: bool = True
    
    # 数据库配置
    DATABASE_URL: str = "mysql://root:20050715@localhost:3306/exam_system"
    
    # Redis配置
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # JWT配置
    SECRET_KEY: str = "your-secret-key-here-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # AI配置
    AI_API_KEY: str = "your-ai-api-key-here"
    AI_MODEL: str = "gpt-3.5-turbo"
    
    # DeepSeek AI配置
    DEEPSEEK_API_KEY: str = "your-deepseek-api-key-here"
    DEEPSEEK_API_URL: str = "https://api.deepseek.com/"
    DEEPSEEK_MODEL: str = "deepseek-chat"
    
    # 邮件配置
    SMTP_SERVER: str = "smtp.example.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = "your-email@example.com"
    SMTP_PASSWORD: str = "your-email-password"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# 创建全局配置实例
settings = Settings()
