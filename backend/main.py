from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.core.database import engine, Base
from app.api import auth, user, question, practice, ai, forum, notification, message, admin
from app.models.user_answer import UserAnswer, UserWrongQuestion, PracticeSession, UserFavorite, ExamSession, ExamQuestion
from app.models.notification import Notification
from app.models.message import Message

# 创建数据库表
Base.metadata.create_all(bind=engine)

# 创建FastAPI应用
app = FastAPI(
    title="AI Exam System API",
    description="AI Exam System API",
    version="1.0.0"
)

# 配置静态文件
app.mount("/static", StaticFiles(directory="static"), name="static")

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.frontend_origins_list,  # 使用配置的前端域名列表
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(auth.router)
app.include_router(user.router)
app.include_router(question.router)
app.include_router(practice.router)
app.include_router(ai.router)
app.include_router(forum.router)
app.include_router(notification.router)
app.include_router(message.router)
app.include_router(admin.router)


@app.get("/")
def read_root():
    """根路径"""
    return {"message": "Welcome to AI Exam System API"}


@app.get("/health")
def health_check():
    """健康检查"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
