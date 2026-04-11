# 驾考学习系统

## 项目简介

这是一个基于前后端分离架构的驾考学习系统，提供题库练习、模拟考试、论坛交流、AI助手等功能，帮助用户高效备考驾照考试。

## 技术栈

### 后端
- **语言**：Python 3.11+
- **框架**：FastAPI
- **数据库**：SQLite
- **缓存**：Redis
- **认证**：JWT + RSA 加密

### 前端
- **框架**：Vue 3 + Quasar Framework
- **路由**：Vue Router
- **状态管理**：Pinia
- **HTTP客户端**：Axios
- **UI组件**：Quasar Components

## 项目结构

```
driver/
├── backend/            # 后端代码
│   ├── app/            # 应用核心
│   │   ├── api/        # API接口
│   │   ├── core/       # 核心配置和工具
│   │   ├── models/     # 数据模型
│   │   ├── schemas/    # 数据验证
│   │   ├── services/   # 业务逻辑
│   │   └── utils/      # 工具函数
│   ├── scripts/        # 脚本文件
│   ├── static/         # 静态资源
│   ├── main.py         # 应用入口
│   └── requirements.txt # 依赖文件
├── frontend/           # 前端代码
│   ├── public/         # 公共资源
│   ├── src/            # 源代码
│   │   ├── assets/     # 静态资源
│   │   ├── components/ # 组件
│   │   ├── layouts/    # 布局
│   │   ├── pages/      # 页面
│   │   ├── router/     # 路由
│   │   ├── services/   # 服务
│   │   └── stores/     # 状态管理
│   ├── package.json    # 依赖配置
│   └── quasar.config.js # Quasar配置
└── README.md           # 项目说明
```

## 核心功能

### 1. 用户管理
- 注册、登录、密码重置
- 个人资料管理
- 学习进度跟踪

### 2. 题库练习
- 按科目分类练习
- 随机练习模式
- 错题集管理
- 收藏题目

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

### 5. AI 助手
- 智能答题解析
- 学习建议
- 模拟对话练习

### 6. 消息通知
- 系统通知
- 私信功能
- 通知管理

### 7. 管理员功能
- 用户管理
- 题目管理
- 论坛内容管理
- 系统设置

## 快速开始

### 后端部署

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

### 前端部署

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

## API 文档

后端提供了完整的 API 文档，可通过以下地址访问：
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 数据库设计

系统使用 SQLite 数据库，主要表结构包括：
- `users` - 用户信息
- `questions` - 题目信息
- `user_answers` - 用户答题记录
- `forum_posts` - 论坛帖子
- `forum_comments` - 论坛评论
- `messages` - 消息记录
- `notifications` - 通知记录

## 安全措施

1. **认证授权**：使用 JWT 令牌进行身份验证，RSA 加密保护敏感信息
2. **输入验证**：使用 Pydantic 进行数据验证
3. **密码安全**：使用 bcrypt 进行密码哈希
4. **CORS 配置**：限制跨域请求来源
5. **错误处理**：统一的错误处理机制，避免敏感信息泄露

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

## 贡献指南

欢迎对项目进行贡献！请遵循以下流程：

1. Fork 仓库
2. 创建特性分支
3. 提交更改
4. 推送到分支
5. 提交 Pull Request

## 许可证

本项目采用 MIT 许可证。

## 联系方式

如有问题或建议，请通过以下方式联系：
- 邮箱：example@example.com
- GitHub Issues：https://github.com/yourusername/driver/issues

---

**版本**：1.0.0
**最后更新**：2026-04-11