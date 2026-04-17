from pydantic_settings import BaseSettings
from typing import Optional, List


class Settings(BaseSettings):
    """应用配置类"""
    # 应用配置
    APP_NAME: str = "AI Exam System"
    DEBUG: bool = True
    
    # 数据库配置
    DATABASE_URL: str
    
    # Redis配置
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # JWT配置
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS配置
    FRONTEND_ORIGINS: str = "http://localhost:8080"
    
    # DeepSeek AI配置
    DEEPSEEK_API_KEY: str
    DEEPSEEK_API_URL: str = "https://api.deepseek.com/"
    DEEPSEEK_MODEL: str = "deepseek-chat"
    
    @property
    def frontend_origins_list(self) -> List[str]:
        """获取前端域名列表"""
        return [origin.strip() for origin in self.FRONTEND_ORIGINS.split(",")]
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# 创建全局配置实例
settings = Settings()
