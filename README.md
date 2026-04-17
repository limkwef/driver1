# 驾考学习系统

## 项目简介

这是一个基于前后端分离架构的驾考学习系统，提供题库练习、模拟考试、论坛交流、AI助手等功能，帮助用户高效备考驾照考试。

## 技术栈

### 后端
- **语言**：Python 3.11+
- **框架**：FastAPI
- **数据库**：MySQL 8.0
- **缓存**：Redis 7.0
- **认证**：JWT + RSA 加密

### 前端
- **框架**：Vue 3 + Quasar Framework
- **路由**：Vue Router
- **状态管理**：Pinia
- **HTTP客户端**：Axios
- **UI组件**：Quasar Components

### 部署
- **容器化**：Docker + Docker Compose
- **反向代理**：Nginx

## 项目结构

```
driver/
├── backend/                          # 后端代码
│   ├── app/                          # 应用核心
│   │   ├── api/                      # API接口
│   │   │   ├── admin.py              # 管理员接口
│   │   │   ├── ai.py                 # AI助手接口
│   │   │   ├── auth.py               # 认证接口
│   │   │   ├── forum.py              # 论坛接口
│   │   │   ├── message.py            # 私信接口
│   │   │   ├── notification.py       # 通知接口
│   │   │   ├── practice.py           # 练习接口
│   │   │   ├── question.py           # 题目接口
│   │   │   └── user.py               # 用户接口
│   │   ├── core/                     # 核心配置和工具
│   │   │   ├── config.py             # 应用配置
│   │   │   ├── database.py           # 数据库连接
│   │   │   ├── redis.py              # Redis连接
│   │   │   └── security.py           # 安全工具
│   │   ├── models/                   # 数据模型
│   │   │   ├── chat_message.py       # 聊天消息模型
│   │   │   ├── forum.py              # 论坛模型
│   │   │   ├── message.py            # 私信模型
│   │   │   ├── notification.py       # 通知模型
│   │   │   ├── question.py           # 题目模型
│   │   │   ├── user.py               # 用户模型
│   │   │   └── user_answer.py        # 答题记录模型
│   │   ├── schemas/                  # 数据验证
│   │   │   ├── ai.py                 # AI请求/响应模式
│   │   │   ├── forum.py              # 论坛模式
│   │   │   ├── message.py            # 私信模式
│   │   │   ├── notification.py       # 通知模式
│   │   │   ├── practice.py           # 练习模式
│   │   │   ├── question.py           # 题目模式
│   │   │   └── user.py               # 用户模式
│   │   ├── services/                 # 业务逻辑
│   │   │   ├── ai_service.py         # AI服务
│   │   │   ├── auth_service.py       # 认证服务
│   │   │   ├── forum_service.py      # 论坛服务
│   │   │   ├── message_service.py    # 私信服务
│   │   │   ├── notification_service.py # 通知服务
│   │   │   ├── practice_service.py   # 练习服务
│   │   │   ├── progress_service.py   # 进度服务
│   │   │   ├── question_service.py   # 题目服务
│   │   │   ├── rsa_service.py        # RSA加密服务
│   │   │   └── user_service.py       # 用户服务
│   │   └── utils/                    # 工具函数
│   ├── scripts/                      # 脚本文件
│   │   ├── questions_sample.json     # 题目示例数据
│   │   └── subject4_questions.json   # 科目四题目数据
│   ├── static/                       # 静态资源
│   │   ├── avatars/                  # 用户头像
│   │   ├── images/                   # 图片资源
│   │   └── videos/                   # 视频资源
│   ├── .env                          # 环境变量
│   ├── .env.docker                   # Docker环境变量
│   ├── .env.example                  # 环境变量示例
│   ├── Dockerfile                    # Docker构建文件
│   ├── main.py                       # 应用入口
│   ├── private_key.pem               # RSA私钥
│   ├── public_key.pem                # RSA公钥
│   └── requirements.txt              # 依赖文件
├── frontend/                         # 前端代码
│   ├── public/                       # 公共资源
│   │   ├── icons/                    # 图标
│   │   ├── images/                   # 图片
│   │   └── favicon.ico               # 网站图标
│   ├── src/                          # 源代码
│   │   ├── assets/                   # 静态资源
│   │   ├── boot/                     # 启动配置
│   │   │   └── axios.js              # Axios配置
│   │   ├── components/               # 组件
│   │   │   ├── AIAssistant.vue       # AI助手组件
│   │   │   ├── CarouselComponent.vue # 轮播图组件
│   │   │   ├── ContentBlock.vue      # 内容块组件
│   │   │   ├── ContentEditor.vue     # 内容编辑器
│   │   │   ├── ForumSearch.vue       # 论坛搜索
│   │   │   ├── GlobalLoading.vue     # 全局加载
│   │   │   ├── LazyImage.vue         # 懒加载图片
│   │   │   ├── MessageIcon.vue       # 消息图标
│   │   │   └── NotificationIcon.vue  # 通知图标
│   │   ├── composables/              # 组合式函数
│   │   │   └── useDraft.ts           # 草稿管理
│   │   ├── css/                      # 样式
│   │   │   ├── app.scss              # 应用样式
│   │   │   └── quasar.variables.scss # Quasar变量
│   │   ├── layouts/                  # 布局
│   │   │   └── MainLayout.vue        # 主布局
│   │   ├── pages/                    # 页面
│   │   │   ├── AdminDashboardPage.vue # 管理员仪表盘
│   │   │   ├── AdminPostsPage.vue    # 管理员帖子管理
│   │   │   ├── AdminUsersPage.vue    # 管理员用户管理
│   │   │   ├── ConversationPage.vue  # 对话页面
│   │   │   ├── ExamHistoryPage.vue   # 考试历史
│   │   │   ├── ExamPage.vue          # 考试页面
│   │   │   ├── ExamResultPage.vue    # 考试结果
│   │   │   ├── ExamSessionPage.vue   # 考试会话
│   │   │   ├── FavoritesPage.vue     # 收藏页面
│   │   │   ├── ForumPage.vue         # 论坛页面
│   │   │   ├── ForumPostDetailPage.vue # 帖子详情
│   │   │   ├── IndexPage.vue         # 首页
│   │   │   ├── LearningReportPage.vue # 学习报告
│   │   │   ├── LoginPage.vue         # 登录页面
│   │   │   ├── MessagesPage.vue      # 消息页面
│   │   │   ├── MyCommentsPage.vue    # 我的评论
│   │   │   ├── MyFollowersPage.vue   # 我的粉丝
│   │   │   ├── MyFollowingPage.vue   # 我的关注
│   │   │   ├── MyPostsPage.vue       # 我的帖子
│   │   │   ├── NotificationsPage.vue # 通知页面
│   │   │   ├── PracticeHistoryPage.vue # 练习历史
│   │   │   ├── PracticePage.vue      # 练习页面
│   │   │   ├── PracticeResultPage.vue # 练习结果
│   │   │   ├── ProfilePage.vue       # 个人资料
│   │   │   ├── QuestionDetailPage.vue # 题目详情
│   │   │   ├── QuestionsPage.vue     # 题库页面
│   │   │   ├── RegisterPage.vue      # 注册页面
│   │   │   ├── UserPostsPage.vue     # 用户帖子
│   │   │   └── WrongQuestionsPage.vue # 错题本
│   │   ├── router/                   # 路由
│   │   │   ├── index.js              # 路由入口
│   │   │   └── routes.js             # 路由配置
│   │   ├── services/                 # 服务
│   │   │   ├── admin-service.js      # 管理员服务
│   │   │   ├── api-service.js        # API服务
│   │   │   ├── cache-service.js      # 缓存服务
│   │   │   ├── encryption-service.js # 加密服务
│   │   │   ├── loading-service.js    # 加载服务
│   │   │   ├── message-service.js    # 消息服务
│   │   │   ├── notification-service.js # 通知服务
│   │   │   └── polling-service.js    # 轮询服务
│   │   ├── stores/                   # 状态管理
│   │   │   ├── ai-assistant-store.js # AI助手状态
│   │   │   ├── auth-store.js         # 认证状态
│   │   │   ├── index.js              # Store入口
│   │   │   └── practice-store.js     # 练习状态
│   │   └── App.vue                   # 根组件
│   ├── Dockerfile                    # Docker构建文件
│   ├── nginx.conf                    # Nginx配置
│   ├── package.json                  # 依赖配置
│   ├── package-lock.json             # 依赖锁定
│   ├── postcss.config.js             # PostCSS配置
│   ├── quasar.config.js              # Quasar配置
│   └── eslint.config.js              # ESLint配置
├── .env                              # 项目环境变量
├── docker-compose.yml                # Docker编排文件
├── API文档.md                        # API文档
└── README.md                         # 项目说明
```

## 核心功能

### 1. 用户管理
- 注册、登录、密码重置
- 个人资料管理
- 学习进度跟踪
- 头像上传

### 2. 题库练习
- 按科目分类练习
- 随机练习模式
- 错题集管理
- 收藏题目
- 练习历史记录

### 3. 模拟考试
- 真实考试环境模拟
- 自动评分和解析
- 考试历史记录
- 成绩分析报告

### 4. 论坛交流
- 帖子发布和回复
- 话题分类
- 点赞和评论
- 用户关注
- 图片和视频上传

### 5. AI 助手
- 智能答题解析
- 学习建议
- 模拟对话练习
- 薄弱点分析
- 考试通过率预测
- 学习趋势分析

### 6. 消息通知
- 系统通知
- 私信功能
- 通知管理

### 7. 管理员功能
- 用户管理
- 题目管理
- 论坛内容管理
- 系统设置
- 批量操作

## 快速开始

### 方式一：本地部署

#### 后端部署

1. **安装依赖**
```bash
cd backend
pip install -r requirements.txt
```

2. **配置环境变量**
编辑 `.env` 文件，设置数据库连接等配置

3. **启动服务**
```bash
python main.py
```
后端服务将在 `http://localhost:8000` 运行

#### 前端部署

1. **安装依赖**
```bash
cd frontend
npm install
```

2. **开发模式运行**
```bash
npm run dev
```
前端服务将在 `http://localhost:8080` 运行

3. **构建生产版本**
```bash
npm run build
```
构建产物将在 `dist` 目录

### 方式二：Docker 部署

1. **确保 Docker 和 Docker Compose 已安装**

2. **配置环境变量**
编辑 `backend/.env.docker` 文件，设置正确的数据库连接等信息

3. **启动所有服务**
```bash
docker-compose up -d
```

4. **查看服务状态**
```bash
docker-compose ps
```

5. **查看日志**
```bash
docker-compose logs -f
```

服务地址：
- 前端：`http://localhost:8080`
- 后端 API：`http://localhost:8000`
- API 文档：`http://localhost:8000/docs`

## API 文档

后端提供了完整的 API 文档，可通过以下地址访问：
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 数据库设计

系统使用 MySQL 数据库，主要表结构包括：
- `users` - 用户信息
- `questions` - 题目信息
- `user_answers` - 用户答题记录
- `user_wrong_questions` - 用户错题本
- `user_favorites` - 用户收藏
- `practice_sessions` - 练习会话
- `exam_sessions` - 考试会话
- `forum_posts` - 论坛帖子
- `forum_comments` - 论坛评论
- `messages` - 消息记录
- `notifications` - 通知记录
- `chat_messages` - AI 聊天消息

## 安全措施

1. **认证授权**：使用 JWT 令牌进行身份验证，RSA 加密保护敏感信息
2. **输入验证**：使用 Pydantic 进行数据验证
3. **密码安全**：使用 bcrypt 进行密码哈希
4. **CORS 配置**：限制跨域请求来源
5. **错误处理**：统一的错误处理机制，避免敏感信息泄露
6. **环境变量管理**：敏感配置通过环境变量管理

## 开发指南

### 代码规范
- 后端：遵循 PEP 8 代码风格
- 前端：遵循 Vue 官方风格指南

### 提交规范
- 使用语义化提交信息
- 提交前运行测试

### 测试
- 后端：使用 pytest 进行单元测试
- 前端：使用 Vitest 进行组件测试

## 未来规划

1. **功能扩展**
   - 增加视频学习资源
   - 开发移动应用
   - 增加社交分享功能

2. **性能优化**
   - 数据库索引优化
   - 缓存策略改进
   - 前端代码分割

3. **安全性增强**
   - 增加双因素认证
   - 实施更严格的权限控制
   - 定期安全审计

