# 项目API文档

## 1. 项目概述

本项目是一个驾驶员考试学习系统，包含用户认证、题目练习、模拟考试、论坛交流、AI辅助学习等功能。API采用RESTful设计风格，使用FastAPI框架实现。

## 2. 基础信息

### 2.1 认证方式

- **认证类型**: Bearer Token (JWT)
- **获取Token**: 通过 `/auth/login` 接口
- **Token使用**: 在请求头中添加 `Authorization: Bearer {token}`
- **Token过期**: 默认30分钟

### 2.2 错误处理

| 状态码 | 描述 | 示例响应 |
|-------|------|--------|
| 200 | 请求成功 | `{"message": "操作成功"}` |
| 400 | 请求参数错误 | `{"detail": "参数错误信息"}` |
| 401 | 未授权 | `{"detail": "无效的认证凭证"}` |
| 403 | 禁止访问 | `{"detail": "无权限执行此操作"}` |
| 404 | 资源不存在 | `{"detail": "资源不存在"}` |
| 500 | 服务器错误 | `{"detail": "服务器内部错误"}` |

### 2.3 基础URL

所有API接口的基础URL为：`http://localhost:8000`

## 3. 认证模块 (Authentication)

### 3.1 注册

**POST /auth/register**

**功能**: 用户注册

**请求体**:
```json
{
  "username": "string",
  "password": "string",
  "email": "string"
}
```

**响应**:
- 成功: `201 Created`
- 失败: `400 Bad Request`

### 3.2 登录

**POST /auth/login**

**功能**: 用户登录获取Token

**请求体**:
```json
{
  "username": "string",
  "password": "string"
}
```

**响应**:
```json
{
  "access_token": "string",
  "token_type": "bearer"
}
```

### 3.3 获取RSA公钥

**GET /auth/public-key**

**功能**: 获取RSA公钥，用于加密登录

**响应**:
```json
{
  "public_key": "string"
}
```

### 3.4 加密登录

**POST /auth/login/encrypted**

**功能**: 使用加密方式登录

**请求体**:
```json
{
  "username": "string",
  "password": "string",
  "timestamp": 1234567890000
}
```

**响应**:
```json
{
  "access_token": "string",
  "token_type": "bearer"
}
```

## 4. 用户模块 (User)

### 4.1 获取当前用户信息

**GET /user/me**

**功能**: 获取当前登录用户的详细信息

**响应**:
```json
{
  "id": 1,
  "username": "string",
  "email": "string",
  "avatar": "string",
  "created_at": "2024-01-01T00:00:00"
}
```

### 4.2 更新用户信息

**PUT /user/me**

**功能**: 更新当前用户的信息

**请求体**:
```json
{
  "username": "string",
  "email": "string"
}
```

**响应**:
```json
{
  "id": 1,
  "username": "string",
  "email": "string",
  "avatar": "string",
  "created_at": "2024-01-01T00:00:00"
}
```

### 4.3 修改密码

**POST /user/change-password**

**功能**: 修改用户密码

**请求体**:
```json
{
  "old_password": "string",
  "new_password": "string"
}
```

**响应**:
```json
{
  "message": "密码修改成功"
}
```

### 4.4 上传头像

**POST /user/upload-avatar**

**功能**: 上传用户头像

**请求体**:
- `file`: 图片文件 (multipart/form-data)

**响应**:
```json
{
  "id": 1,
  "username": "string",
  "email": "string",
  "avatar": "string",
  "created_at": "2024-01-01T00:00:00"
}
```

### 4.5 获取指定用户信息

**GET /user/users/{user_id}**

**功能**: 获取指定用户的信息

**响应**:
```json
{
  "id": 1,
  "username": "string",
  "email": "string",
  "avatar": "string",
  "created_at": "2024-01-01T00:00:00"
}
```

## 5. 题目模块 (Questions)

### 5.1 获取题目列表

**GET /questions**

**功能**: 获取题目列表，支持筛选和分页

**查询参数**:
- `subject`: 科目 (subject1/subject4)
- `chapter`: 章节
- `question_type`: 题型 (single_choice/multiple_choice/judgment)
- `difficulty`: 难度 (easy/medium/hard)
- `page`: 页码 (默认1)
- `page_size`: 每页数量 (默认20)

**响应**:
```json
{
  "items": [
    {
      "id": 1,
      "content": "string",
      "options": ["选项1", "选项2", "选项3", "选项4"],
      "correct_answer": "A",
      "explanation": "解析",
      "subject": "subject1",
      "chapter": "第一章",
      "question_type": "single_choice",
      "difficulty": "easy"
    }
  ],
  "total": 100,
  "page": 1,
  "page_size": 20
}
```

### 5.2 随机获取题目

**GET /questions/random**

**功能**: 随机获取指定数量的题目

**查询参数**:
- `count`: 题目数量 (1-100)
- `subject`: 科目
- `question_type`: 题型

**响应**:
```json
[
  {
    "id": 1,
    "content": "string",
    "options": ["选项1", "选项2", "选项3", "选项4"],
    "correct_answer": "A",
    "explanation": "解析",
    "subject": "subject1",
    "chapter": "第一章",
    "question_type": "single_choice",
    "difficulty": "easy"
  }
]
```

### 5.3 获取章节列表

**GET /questions/chapters**

**功能**: 获取所有章节列表

**查询参数**:
- `subject`: 科目 (可选)

**响应**:
```json
["第一章", "第二章", "第三章"]
```

### 5.4 搜索题目

**GET /questions/search**

**功能**: 搜索题目，支持关键词和筛选

**查询参数**:
- `keyword`: 搜索关键词
- `subject`: 科目
- `chapter`: 章节
- `question_type`: 题型
- `page`: 页码
- `page_size`: 每页数量

**响应**:
```json
{
  "questions": [
    {
      "id": 1,
      "content": "string",
      "options": ["选项1", "选项2", "选项3", "选项4"],
      "correct_answer": "A",
      "explanation": "解析",
      "subject": "subject1",
      "chapter": "第一章",
      "question_type": "single_choice",
      "difficulty": "easy"
    }
  ],
  "total": 10,
  "page": 1,
  "page_size": 20
}
```

### 5.5 获取单题详情

**GET /questions/{question_id}**

**功能**: 获取单个题目的详细信息

**响应**:
```json
{
  "id": 1,
  "content": "string",
  "options": ["选项1", "选项2", "选项3", "选项4"],
  "correct_answer": "A",
  "explanation": "解析",
  "subject": "subject1",
  "chapter": "第一章",
  "question_type": "single_choice",
  "difficulty": "easy"
}
```

## 6. 练习模块 (Practice)

### 6.1 开始练习

**POST /practice/start**

**功能**: 创建练习会话，开始练习

**请求体**:
```json
{
  "subject": "subject1",
  "question_count": 10
}
```

**响应**:
```json
{
  "session_id": 1,
  "questions": [
    {
      "id": 1,
      "content": "string",
      "options": ["选项1", "选项2", "选项3", "选项4"],
      "question_type": "single_choice"
    }
  ]
}
```

### 6.2 提交答案

**POST /practice/submit**

**功能**: 提交答案并获取结果

**请求体**:
```json
{
  "question_id": 1,
  "user_answer": "A"
}
```

**响应**:
```json
{
  "question_id": 1,
  "user_answer": "A",
  "correct_answer": "A",
  "is_correct": true,
  "explanation": "解析"
}
```

### 6.3 获取错题本

**GET /practice/wrong-questions**

**功能**: 获取用户的错题本

**查询参数**:
- `page`: 页码
- `page_size`: 每页数量

**响应**:
```json
{
  "items": [
    {
      "question_id": 1,
      "content": "string",
      "options": ["选项1", "选项2", "选项3", "选项4"],
      "user_answer": "B",
      "correct_answer": "A",
      "explanation": "解析",
      "subject": "subject1",
      "chapter": "第一章",
      "wrong_count": 2,
      "last_wrong_time": "2024-01-01T00:00:00"
    }
  ],
  "total": 5
}
```

### 6.4 从错题本移除题目

**DELETE /practice/wrong-questions/{question_id}**

**功能**: 从错题本中移除指定题目

**响应**:
```json
{
  "message": "题目已从错题本移除"
}
```

### 6.5 开始错题练习

**POST /practice/wrong-practice**

**功能**: 基于错题本开始练习

**请求体**:
```json
{
  "subject": "subject1",
  "question_count": 5
}
```

**响应**:
```json
{
  "session_id": 2,
  "questions": [
    {
      "id": 1,
      "content": "string",
      "options": ["选项1", "选项2", "选项3", "选项4"],
      "question_type": "single_choice"
    }
  ]
}
```

### 6.6 获取练习历史

**GET /practice/history**

**功能**: 获取用户的练习历史

**查询参数**:
- `page`: 页码
- `page_size`: 每页数量

**响应**:
```json
{
  "items": [
    {
      "id": 1,
      "subject": "subject1",
      "question_count": 10,
      "correct_count": 8,
      "correct_rate": 80.0,
      "create_time": "2024-01-01T00:00:00"
    }
  ],
  "total": 10,
  "page": 1,
  "page_size": 20
}
```

### 6.7 获取练习结果

**GET /practice/result/{session_id}**

**功能**: 获取练习会话的详细结果

**响应**:
```json
{
  "session_id": 1,
  "subject": "subject1",
  "question_count": 10,
  "correct_count": 8,
  "correct_rate": 80.0,
  "answers": [
    {
      "question_id": 1,
      "user_answer": "A",
      "correct_answer": "A",
      "is_correct": true
    }
  ],
  "create_time": "2024-01-01T00:00:00"
}
```

### 6.8 收藏题目

**POST /practice/favorites**

**功能**: 添加题目到收藏夹

**请求体**:
```json
{
  "question_id": 1,
  "note": "重要题目"
}
```

**响应**:
```json
{
  "message": "收藏成功",
  "id": 1
}
```

### 6.9 取消收藏

**DELETE /practice/favorites/{question_id}**

**功能**: 从收藏夹中移除题目

**响应**:
```json
{
  "message": "已取消收藏"
}
```

### 6.10 检查是否已收藏

**GET /practice/favorites/{question_id}/check**

**功能**: 检查指定题目是否已收藏

**响应**:
```json
{
  "is_favorited": true
}
```

### 6.11 获取收藏列表

**GET /practice/favorites**

**功能**: 获取用户的收藏列表

**查询参数**:
- `page`: 页码
- `page_size`: 每页数量
- `subject`: 科目筛选

**响应**:
```json
{
  "items": [
    {
      "id": 1,
      "question_id": 1,
      "content": "string",
      "options": ["选项1", "选项2", "选项3", "选项4"],
      "subject": "subject1",
      "chapter": "第一章",
      "note": "重要题目",
      "created_at": "2024-01-01T00:00:00"
    }
  ],
  "total": 5
}
```

### 6.12 开始收藏练习

**POST /practice/favorite-practice**

**功能**: 基于收藏夹开始练习

**请求体**:
```json
{
  "subject": "subject1",
  "question_count": 5
}
```

**响应**:
```json
{
  "session_id": 3,
  "questions": [
    {
      "id": 1,
      "content": "string",
      "options": ["选项1", "选项2", "选项3", "选项4"],
      "question_type": "single_choice"
    }
  ]
}
```

### 6.13 获取练习统计

**GET /practice/stats**

**功能**: 获取用户的练习统计信息

**响应**:
```json
{
  "total_practice": 10,
  "total_questions": 100,
  "correct_rate": 85.5,
  "total_wrong": 15,
  "total_favorites": 5
}
```

### 6.14 获取练习历史列表

**GET /practice/history/list**

**功能**: 获取用户的练习历史列表

**查询参数**:
- `page`: 页码
- `page_size`: 每页数量

**响应**:
```json
{
  "items": [
    {
      "id": 1,
      "subject": "subject1",
      "question_count": 10,
      "correct_count": 8,
      "correct_rate": 80.0,
      "create_time": "2024-01-01T00:00:00"
    }
  ],
  "total": 10
}
```

### 6.15 删除练习记录

**DELETE /practice/history/{session_id}**

**功能**: 删除指定的练习记录

**响应**:
```json
{
  "message": "删除成功"
}
```

### 6.16 批量删除练习记录

**POST /practice/history/batch-delete**

**功能**: 批量删除练习记录

**请求体**:
```json
{
  "ids": [1, 2, 3]
}
```

**响应**:
```json
{
  "message": "成功删除 3 条记录"
}
```

### 6.17 获取最后练习时间

**GET /practice/last-practice-time**

**功能**: 获取用户最后一次练习的时间

**响应**:
```json
{
  "last_practice_time": "2024-01-01T00:00:00"
}
```

### 6.18 获取最后考试时间

**GET /practice/last-exam-time**

**功能**: 获取用户最后一次考试的时间

**响应**:
```json
{
  "last_exam_time": "2024-01-01T00:00:00"
}
```

### 6.19 获取错题统计

**GET /practice/wrong-stats**

**功能**: 获取错题统计

**响应**:
```json
{
  "total_wrong": 10,
  "subject_stats": {
    "subject1": 8,
    "subject4": 2
  }
}
```

### 6.20 获取错题详情

**GET /practice/wrong-questions/{question_id}/detail**

**功能**: 获取错题详情

**响应**:
```json
{
  "question_id": 1,
  "content": "题目内容",
  "options": ["选项1", "选项2", "选项3", "选项4"],
  "user_answer": "B",
  "correct_answer": "A",
  "explanation": "解析",
  "wrong_count": 2,
  "last_wrong_time": "2024-01-01T00:00:00"
}
```

### 6.21 获取收藏统计

**GET /practice/favorites/stats**

**功能**: 获取收藏统计

**响应**:
```json
{
  "total_favorites": 5,
  "subject_stats": {
    "subject1": 3,
    "subject4": 2
  }
}
```

### 6.22 开始模拟考试

**POST /practice/exam/start**

**功能**: 开始模拟考试

**请求体**:
```json
{
  "exam_type": "subject1",
  "question_count": 100,
  "time_limit": 45
}
```

**响应**:
```json
{
  "session_id": 1,
  "exam_type": "subject1",
  "question_count": 100,
  "time_limit": 45,
  "start_time": "2024-01-01T00:00:00"
}
```

### 6.17 获取考试题目列表

**GET /practice/exam/{exam_session_id}/questions**

**功能**: 获取考试的题目列表

**响应**:
```json
{
  "session_id": 1,
  "questions": [
    {
      "id": 1,
      "content": "string",
      "options": ["选项1", "选项2", "选项3", "选项4"],
      "question_type": "single_choice"
    }
  ]
}
```

### 6.18 提交考试答案

**POST /practice/exam/submit**

**功能**: 提交考试答案

**请求体**:
```json
{
  "exam_session_id": 1,
  "question_order": 1,
  "user_answer": "A"
}
```

**响应**:
```json
{
  "question_order": 1,
  "is_correct": true
}
```

### 6.19 结束考试

**POST /practice/exam/finish/{exam_session_id}**

**功能**: 结束考试并获取结果

**响应**:
```json
{
  "session_id": 1,
  "exam_type": "subject1",
  "question_count": 100,
  "correct_count": 90,
  "user_score": 90,
  "passing_score": 90,
  "is_passed": true,
  "duration": 40,
  "start_time": "2024-01-01T00:00:00",
  "end_time": "2024-01-01T00:40:00"
}
```

### 6.20 获取考试详情

**GET /practice/exam/{exam_session_id}/detail**

**功能**: 获取考试的详细信息

**响应**:
```json
{
  "session_id": 1,
  "exam_type": "subject1",
  "question_count": 100,
  "correct_count": 90,
  "user_score": 90,
  "passing_score": 90,
  "is_passed": true,
  "duration": 40,
  "start_time": "2024-01-01T00:00:00",
  "end_time": "2024-01-01T00:40:00",
  "answers": [
    {
      "question_id": 1,
      "question_order": 1,
      "user_answer": "A",
      "correct_answer": "A",
      "is_correct": true
    }
  ]
}
```

### 6.21 获取考试历史

**GET /practice/exam/history**

**功能**: 获取用户的考试历史

**查询参数**:
- `page`: 页码
- `page_size`: 每页数量

**响应**:
```json
{
  "items": [
    {
      "id": 1,
      "exam_type": "subject1",
      "question_count": 100,
      "user_score": 90,
      "passing_score": 90,
      "is_passed": true,
      "duration": 40,
      "start_time": "2024-01-01T00:00:00"
    }
  ],
  "total": 5
}
```

### 6.22 删除考试记录

**DELETE /practice/exam/{session_id}**

**功能**: 删除指定的考试记录

**响应**:
```json
{
  "message": "删除成功"
}
```

## 7. 论坛模块 (Forum)

### 7.1 获取板块列表

**GET /forum/categories**

**功能**: 获取论坛板块列表

**响应**:
```json
[
  {
    "id": 1,
    "name": "科目一讨论",
    "description": "科目一相关讨论"
  }
]
```

### 7.2 获取推荐文章

**GET /forum/recommended**

**功能**: 获取推荐文章列表（轮播图）

**查询参数**:
- `limit`: 推荐文章数量 (1-10)

**响应**:
```json
[
  {
    "id": 1,
    "title": "科目一考试技巧",
    "content": "内容摘要",
    "cover_image": "图片URL",
    "author": "用户名",
    "author_avatar": "头像URL",
    "like_count": 10,
    "comment_count": 5,
    "view_count": 100,
    "created_at": "2024-01-01T00:00:00"
  }
]
```

### 7.3 获取帖子列表

**GET /forum/posts**

**功能**: 获取帖子列表，支持筛选和搜索

**查询参数**:
- `category_id`: 板块ID
- `search`: 搜索关键词
- `page`: 页码
- `page_size`: 每页数量

**响应**:
```json
{
  "items": [
    {
      "id": 1,
      "title": "科目一考试技巧",
      "content": "内容摘要",
      "cover_image": "图片URL",
      "category": "科目一讨论",
      "author": "用户名",
      "author_avatar": "头像URL",
      "like_count": 10,
      "comment_count": 5,
      "view_count": 100,
      "is_liked": false,
      "is_read": false,
      "created_at": "2024-01-01T00:00:00"
    }
  ],
  "total": 50,
  "page": 1,
  "page_size": 10
}
```

### 7.4 获取帖子详情

**GET /forum/posts/{post_id}**

**功能**: 获取帖子详细信息

**响应**:
```json
{
  "id": 1,
  "title": "科目一考试技巧",
  "content": "完整内容",
  "content_blocks": [
    {
      "type": "text",
      "content": "文本内容"
    },
    {
      "type": "image",
      "url": "图片URL"
    }
  ],
  "cover_image": "图片URL",
  "category": "科目一讨论",
  "author": "用户名",
  "author_avatar": "头像URL",
  "author_id": 1,
  "like_count": 10,
  "comment_count": 5,
  "view_count": 100,
  "is_liked": false,
  "is_read": false,
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

### 7.5 发布帖子

**POST /forum/posts**

**功能**: 发布新帖子

**请求体**:
```json
{
  "title": "标题",
  "content": "内容",
  "content_blocks": [
    {
      "type": "text",
      "content": "文本内容"
    }
  ],
  "cover_image": "图片URL",
  "category_id": 1
}
```

**响应**:
```json
{
  "id": 1,
  "title": "标题",
  "content": "内容",
  "content_blocks": [
    {
      "type": "text",
      "content": "文本内容"
    }
  ],
  "cover_image": "图片URL",
  "category": "科目一讨论",
  "author": "用户名",
  "author_avatar": "头像URL",
  "author_id": 1,
  "like_count": 0,
  "comment_count": 0,
  "view_count": 0,
  "is_liked": false,
  "is_read": false,
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

### 7.6 编辑帖子

**PUT /forum/posts/{post_id}**

**功能**: 编辑现有帖子

**请求体**:
```json
{
  "title": "标题",
  "content": "内容",
  "content_blocks": [
    {
      "type": "text",
      "content": "文本内容"
    }
  ],
  "cover_image": "图片URL",
  "category_id": 1
}
```

**响应**:
```json
{
  "id": 1,
  "title": "标题",
  "content": "内容",
  "content_blocks": [
    {
      "type": "text",
      "content": "文本内容"
    }
  ],
  "cover_image": "图片URL",
  "category": "科目一讨论",
  "author": "用户名",
  "author_avatar": "头像URL",
  "author_id": 1,
  "like_count": 10,
  "comment_count": 5,
  "view_count": 100,
  "is_liked": false,
  "is_read": false,
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

### 7.7 删除帖子

**DELETE /forum/posts/{post_id}**

**功能**: 删除指定帖子

**响应**:
```json
{
  "message": "帖子删除成功"
}
```

### 7.8 点赞帖子

**POST /forum/posts/{post_id}/like**

**功能**: 点赞或取消点赞帖子

**响应**:
```json
{
  "liked": true,
  "like_count": 11
}
```

### 7.9 标记帖子为已读

**POST /forum/posts/{post_id}/read**

**功能**: 标记帖子为已读

**响应**:
```json
{
  "success": true,
  "message": "标记成功"
}
```

### 7.10 重新排序内容块

**POST /forum/posts/{post_id}/reorder**

**功能**: 重新排序帖子的内容块

**请求体**:
```json
[
  {"id": 1, "order": 2},
  {"id": 2, "order": 1}
]
```

**响应**:
```json
{
  "message": "内容块排序更新成功",
  "content_blocks": [
    {
      "id": 2,
      "type": "text",
      "content": "文本内容",
      "order": 1
    },
    {
      "id": 1,
      "type": "image",
      "url": "图片URL",
      "order": 2
    }
  ]
}
```

### 7.11 获取帖子评论

**GET /forum/posts/{post_id}/comments**

**功能**: 获取帖子的评论列表

**响应**:
```json
{
  "items": [
    {
      "id": 1,
      "post_id": 1,
      "content": "评论内容",
      "author": "用户名",
      "author_avatar": "头像URL",
      "author_id": 1,
      "like_count": 0,
      "is_liked": false,
      "created_at": "2024-01-01T00:00:00"
    }
  ],
  "total": 5
}
```

### 7.12 发表评论

**POST /forum/posts/{post_id}/comments**

**功能**: 为帖子发表评论

**请求体**:
```json
{
  "content": "评论内容"
}
```

**响应**:
```json
{
  "id": 1,
  "post_id": 1,
  "content": "评论内容",
  "author": "用户名",
  "author_avatar": "头像URL",
  "author_id": 1,
  "like_count": 0,
  "is_liked": false,
  "created_at": "2024-01-01T00:00:00"
}
```

### 7.13 删除评论

**DELETE /forum/comments/{comment_id}**

**功能**: 删除指定评论

**响应**:
```json
{
  "message": "评论删除成功"
}
```

### 7.14 点赞评论

**POST /forum/comments/{comment_id}/like**

**功能**: 点赞或取消点赞评论

**响应**:
```json
{
  "liked": true,
  "like_count": 1
}
```

### 7.15 获取我的帖子

**GET /forum/my/posts**

**功能**: 获取当前用户发布的帖子

**查询参数**:
- `search`: 搜索关键词
- `page`: 页码
- `page_size`: 每页数量

**响应**:
```json
{
  "items": [
    {
      "id": 1,
      "title": "科目一考试技巧",
      "content": "内容摘要",
      "cover_image": "图片URL",
      "category": "科目一讨论",
      "author": "用户名",
      "author_avatar": "头像URL",
      "like_count": 10,
      "comment_count": 5,
      "view_count": 100,
      "is_liked": false,
      "is_read": false,
      "created_at": "2024-01-01T00:00:00"
    }
  ],
  "total": 5,
  "page": 1,
  "page_size": 10
}
```

### 7.16 获取指定用户的帖子

**GET /forum/users/{user_id}/posts**

**功能**: 获取指定用户发布的帖子

**查询参数**:
- `search`: 搜索关键词
- `page`: 页码
- `page_size`: 每页数量

**响应**:
```json
{
  "items": [
    {
      "id": 1,
      "title": "科目一考试技巧",
      "content": "内容摘要",
      "cover_image": "图片URL",
      "category": "科目一讨论",
      "author": "用户名",
      "author_avatar": "头像URL",
      "like_count": 10,
      "comment_count": 5,
      "view_count": 100,
      "is_liked": false,
      "is_read": false,
      "created_at": "2024-01-01T00:00:00"
    }
  ],
  "total": 5,
  "page": 1,
  "page_size": 10
}
```

### 7.17 获取我的评论

**GET /forum/my/comments**

**功能**: 获取当前用户发布的评论

**查询参数**:
- `search`: 搜索关键词
- `page`: 页码
- `page_size`: 每页数量

**响应**:
```json
[
  {
    "id": 1,
    "post_id": 1,
    "post_title": "科目一考试技巧",
    "content": "评论内容",
    "author": "用户名",
    "author_avatar": "头像URL",
    "author_id": 1,
    "like_count": 0,
    "is_liked": false,
    "created_at": "2024-01-01T00:00:00"
  }
]
```

### 7.18 关注用户

**POST /forum/users/{user_id}/follow**

**功能**: 关注或取消关注用户

**响应**:
```json
{
  "following": true,
  "message": "关注成功"
}
```

### 7.19 获取关注列表

**GET /forum/my/following**

**功能**: 获取当前用户的关注列表

**响应**:
```json
[
  {
    "id": 2,
    "username": "用户名",
    "avatar": "头像URL",
    "is_following": true
  }
]
```

### 7.20 获取粉丝列表

**GET /forum/my/followers**

**功能**: 获取当前用户的粉丝列表

**响应**:
```json
[
  {
    "id": 3,
    "username": "用户名",
    "avatar": "头像URL",
    "is_following": false
  }
]
```

### 7.21 获取关注用户的帖子

**GET /forum/my/following/posts**

**功能**: 获取关注用户发布的帖子

**查询参数**:
- `page`: 页码
- `page_size`: 每页数量

**响应**:
```json
{
  "items": [
    {
      "id": 1,
      "title": "科目一考试技巧",
      "content": "内容摘要",
      "cover_image": "图片URL",
      "category": "科目一讨论",
      "author": "用户名",
      "author_avatar": "头像URL",
      "like_count": 10,
      "comment_count": 5,
      "view_count": 100,
      "is_liked": false,
      "is_read": false,
      "created_at": "2024-01-01T00:00:00"
    }
  ],
  "total": 10,
  "page": 1,
  "page_size": 10
}
```

### 7.22 上传文件（图片/视频）

**POST /forum/upload**

**功能**: 上传文件（图片/视频）

**请求体**:
- `file`: 文件 (multipart/form-data)

**支持的文件类型**:
- 图片: jpg, jpeg, png, gif, webp (最大10MB)
- 视频: mp4, mov, avi, wmv, flv, mkv (最大50MB)

**响应**:
```json
{
  "filename": "文件名",
  "url": "/static/images/文件名" 或 "/static/videos/文件名",
  "size": 1024,
  "type": "image" 或 "video"
}
```

### 7.23 批量上传文件（图片/视频）

**POST /forum/upload/multiple**

**功能**: 批量上传文件（图片/视频）

**请求体**:
- `files`: 文件列表 (multipart/form-data)

**响应**:
```json
{
  "files": [
    {
      "filename": "文件名1",
      "url": "/static/images/文件名1",
      "size": 1024,
      "type": "image"
    },
    {
      "filename": "文件名2",
      "url": "/static/videos/文件名2",
      "size": 2048,
      "type": "video"
    }
  ],
  "count": 2
}
```

## 8. AI模块 (AI)

### 8.1 分析用户薄弱点

**POST /ai/analyze**

**功能**: 分析用户的薄弱章节

**请求体**:
```json
{
  "subject": "subject1"
}
```

**响应**:
```json
{
  "subject": "subject1",
  "weak_chapters": [
    {
      "chapter": "第一章",
      "wrong_rate": 0.8,
      "total_questions": 10,
      "wrong_count": 8
    }
  ],
  "overall_score": 75
}
```

### 8.2 智能推荐题目

**POST /ai/recommend**

**功能**: 基于用户薄弱点推荐题目

**请求体**:
```json
{
  "subject": "subject1",
  "weak_chapters": ["第一章", "第二章"],
  "question_count": 10
}
```

**响应**:
```json
{
  "questions": [
    {
      "id": 1,
      "content": "string",
      "options": ["选项1", "选项2", "选项3", "选项4"],
      "question_type": "single_choice"
    }
  ],
  "recommendation_reason": "基于您在第一章和第二章的薄弱表现"
}
```

### 8.3 AI解析题目

**POST /ai/explain**

**功能**: 使用AI解析题目

**请求体**:
```json
{
  "question_content": "题目内容",
  "options": ["选项1", "选项2", "选项3", "选项4"],
  "correct_answer": "A"
}
```

**响应**:
```json
{
  "explanation": "详细解析",
  "difficulty": "medium",
  "related_knowledge": "相关知识点"
}
```

### 8.4 与AI助手聊天

**POST /ai/chat**

**功能**: 与AI助手进行对话

**请求体**:
```json
{
  "message": "你好，我想了解科目一的考试技巧",
  "session_id": "会话ID"
}
```

**响应**:
```json
{
  "message": "AI助手的回答",
  "session_id": "会话ID",
  "timestamp": "2024-01-01T00:00:00"
}
```

### 8.5 获取聊天历史

**GET /ai/chat/history/{session_id}**

**功能**: 获取指定会话的聊天历史

**响应**:
```json
{
  "messages": [],
  "session_id": "会话ID"
}
```

### 8.6 预测考试通过率

**POST /ai/predict**

**功能**: 预测考试通过率

**请求体**:
```json
{
  "subject": "subject1"
}
```

**响应**:
```json
{
  "pass_rate": 85.5,
  "recommendation": "建议加强第一章的学习"
}
```

### 8.7 获取学习趋势

**POST /ai/trend**

**功能**: 获取学习趋势

**请求体**:
```json
{
  "subject": "subject1"
}
```

**响应**:
```json
{
  "trend_data": [
    {
      "date": "2024-01-01",
      "correct_rate": 70.0
    },
    {
      "date": "2024-01-02",
      "correct_rate": 75.0
    }
  ],
  "overall_trend": "上升"
}
```

### 8.8 AI解析题目

**POST /ai/analyze-question**

**功能**: AI解析题目

**请求体**:
```json
{
  "question_id": 1
}
```

**响应**:
```json
{
  "explanation": "详细解析",
  "difficulty": "medium",
  "related_knowledge": "相关知识点"
}
```

## 9. 消息模块 (Messages)

### 9.1 获取对话列表

**GET /messages/conversations**

**功能**: 获取当前用户的所有对话列表

**响应**:
```json
{
  "items": [
    {
      "user_id": 2,
      "username": "用户名",
      "avatar": "头像URL",
      "last_message": "最后一条消息",
      "last_message_time": "2024-01-01T00:00:00",
      "unread_count": 2
    }
  ],
  "total": 5
}
```

### 9.2 获取对话消息

**GET /messages/conversation/{user_id}**

**功能**: 获取与特定用户的对话消息

**查询参数**:
- `page`: 页码
- `page_size`: 每页数量

**响应**:
```json
{
  "items": [
    {
      "id": 1,
      "sender_id": 2,
      "sender_name": "用户名",
      "sender_avatar": "头像URL",
      "receiver_id": 1,
      "content": "消息内容",
      "is_read": false,
      "created_at": "2024-01-01T00:00:00"
    }
  ],
  "total": 20
}
```

### 9.3 发送私信

**POST /messages**

**功能**: 发送私信给其他用户

**请求体**:
```json
{
  "receiver_id": 2,
  "content": "消息内容"
}
```

**响应**:
```json
{
  "id": 1,
  "sender_id": 1,
  "receiver_id": 2,
  "content": "消息内容",
  "is_read": false,
  "created_at": "2024-01-01T00:00:00"
}
```

### 9.4 标记消息为已读

**PUT /messages/{message_id}/read**

**功能**: 标记单个消息为已读

**响应**:
```json
{
  "id": 1,
  "sender_id": 2,
  "receiver_id": 1,
  "content": "消息内容",
  "is_read": true,
  "created_at": "2024-01-01T00:00:00"
}
```

### 9.5 标记所有消息为已读

**PUT /messages/conversation/{user_id}/read-all**

**功能**: 标记与特定用户的所有消息为已读

**响应**:
```json
{
  "message": "已标记 5 条消息为已读"
}
```

### 9.6 获取未读消息数量

**GET /messages/unread/count**

**功能**: 获取当前用户的未读消息数量

**响应**:
```json
{
  "unread_count": 5
}
```

## 10. 通知模块 (Notifications)

### 10.1 获取通知列表

**GET /notifications**

**功能**: 获取当前用户的通知列表

**查询参数**:
- `page`: 页码
- `page_size`: 每页数量

**响应**:
```json
{
  "items": [
    {
      "id": 1,
      "type": "like",
      "content": "用户点赞了你的帖子",
      "related_id": 1,
      "is_read": false,
      "created_at": "2024-01-01T00:00:00"
    }
  ],
  "total": 10,
  "unread_count": 3
}
```

### 10.2 获取单个通知详情

**GET /notifications/{notification_id}**

**功能**: 获取单个通知的详细信息

**响应**:
```json
{
  "id": 1,
  "type": "like",
  "content": "用户点赞了你的帖子",
  "related_id": 1,
  "is_read": false,
  "created_at": "2024-01-01T00:00:00"
}
```

### 10.3 标记通知为已读

**PUT /notifications/{notification_id}/read**

**功能**: 标记单个通知为已读

**响应**:
```json
{
  "message": "标记成功"
}
```

### 10.4 标记所有通知为已读

**PUT /notifications/read-all**

**功能**: 标记所有通知为已读

**响应**:
```json
{
  "message": "已标记 5 条通知为已读"
}
```

### 10.5 删除通知

**DELETE /notifications/{notification_id}**

**功能**: 删除指定通知

**响应**:
```json
{
  "message": "删除成功"
}
```

### 10.6 获取未读通知数量

**GET /notifications/unread/count**

**功能**: 获取当前用户的未读通知数量

**响应**:
```json
{
  "count": 3
}
```

## 11. 管理员模块 (Admin)

### 11.1 获取用户列表

**GET /admin/users**

**功能**: 获取用户列表，支持筛选（需要管理员权限）

**查询参数**:
- `skip`: 跳过数量
- `limit`: 限制数量
- `status`: 用户状态 (true/false)
- `role`: 用户角色 (user/admin)

**响应**:
```json
[
  {
    "id": 1,
    "username": "string",
    "email": "string",
    "avatar": "string",
    "created_at": "2024-01-01T00:00:00"
  }
]
```

### 11.2 更新用户状态

**PUT /admin/users/{user_id}/status**

**功能**: 更新用户状态（启用/禁用）（需要管理员权限）

**请求体**:
```json
{
  "status": true
}
```

**响应**:
```json
{
  "message": "用户状态更新成功",
  "user": {
    "id": 1,
    "username": "string",
    "email": "string",
    "avatar": "string",
    "created_at": "2024-01-01T00:00:00"
  }
}
```

### 11.3 更新用户角色

**PUT /admin/users/{user_id}/role**

**功能**: 更新用户角色（需要管理员权限）

**请求体**:
```json
{
  "role": "admin"
}
```

**响应**:
```json
{
  "message": "用户角色更新成功",
  "user": {
    "id": 1,
    "username": "string",
    "email": "string",
    "avatar": "string",
    "created_at": "2024-01-01T00:00:00"
  }
}
```

### 11.4 删除用户

**DELETE /admin/users/{user_id}**

**功能**: 删除用户（需要管理员权限）

**响应**:
```json
{
  "message": "用户删除成功"
}
```

### 11.5 获取帖子列表

**GET /admin/posts**

**功能**: 获取所有帖子（需要管理员权限）

**查询参数**:
- `skip`: 跳过数量
- `limit`: 限制数量
- `user_id`: 用户ID（可选）

**响应**:
```json
[
  {
    "id": 1,
    "title": "标题",
    "content": "内容",
    "cover_image": "图片URL",
    "category": "板块名称",
    "author": "用户名",
    "author_avatar": "头像URL",
    "like_count": 10,
    "comment_count": 5,
    "view_count": 100,
    "created_at": "2024-01-01T00:00:00"
  }
]
```

### 11.6 删除帖子

**DELETE /admin/posts/{post_id}**

**功能**: 删除帖子（需要管理员权限）

**响应**:
```json
{
  "message": "帖子删除成功"
}
```

### 11.7 批量删除帖子

**POST /admin/posts/batch/delete**

**功能**: 批量删除帖子（需要管理员权限）

**请求体**:
```json
{
  "post_ids": [1, 2, 3]
}
```

**响应**:
```json
{
  "message": "批量删除成功"
}
```

### 11.8 获取仪表盘数据

**GET /admin/dashboard**

**功能**: 获取管理员仪表盘数据（需要管理员权限）

**响应**:
```json
{
  "total_users": 100,
  "active_users": 80,
  "admin_users": 5,
  "total_posts": 200
}
```

## 12. 数据模型

### 12.1 用户 (User)

| 字段 | 类型 | 描述 |
|------|------|------|
| id | integer | 用户ID |
| username | string | 用户名 |
| email | string | 邮箱 |
| password_hash | string | 密码哈希 |
| avatar | string | 头像URL |
| created_at | datetime | 创建时间 |

### 12.2 题目 (Question)

| 字段 | 类型 | 描述 |
|------|------|------|
| id | integer | 题目ID |
| content | string | 题目内容 |
| options | array | 选项列表 |
| correct_answer | string | 正确答案 |
| explanation | string | 解析 |
| subject | string | 科目 |
| chapter | string | 章节 |
| question_type | string | 题型 |
| difficulty | string | 难度 |

### 12.3 练习会话 (PracticeSession)

| 字段 | 类型 | 描述 |
|------|------|------|
| id | integer | 会话ID |
| user_id | integer | 用户ID |
| subject | string | 科目 |
| question_count | integer | 题目数量 |
| correct_count | integer | 正确数量 |
| create_time | datetime | 创建时间 |

### 12.4 考试会话 (ExamSession)

| 字段 | 类型 | 描述 |
|------|------|------|
| id | integer | 会话ID |
| user_id | integer | 用户ID |
| exam_type | string | 考试类型 |
| question_count | integer | 题目数量 |
| user_score | integer | 用户得分 |
| passing_score | integer | 及格分数 |
| is_passed | boolean | 是否通过 |
| duration | integer | 考试时长(分钟) |
| start_time | datetime | 开始时间 |
| end_time | datetime | 结束时间 |

### 12.5 帖子 (ForumPost)

| 字段 | 类型 | 描述 |
|------|------|------|
| id | integer | 帖子ID |
| title | string | 标题 |
| content | string | 内容 |
| content_blocks | array | 内容块 |
| cover_image | string | 封面图片 |
| category_id | integer | 板块ID |
| user_id | integer | 作者ID |
| like_count | integer | 点赞数 |
| comment_count | integer | 评论数 |
| view_count | integer | 浏览数 |
| created_at | datetime | 创建时间 |
| updated_at | datetime | 更新时间 |

### 12.6 评论 (ForumComment)

| 字段 | 类型 | 描述 |
|------|------|------|
| id | integer | 评论ID |
| post_id | integer | 帖子ID |
| user_id | integer | 作者ID |
| content | string | 内容 |
| like_count | integer | 点赞数 |
| created_at | datetime | 创建时间 |

### 12.7 消息 (Message)

| 字段 | 类型 | 描述 |
|------|------|------|
| id | integer | 消息ID |
| sender_id | integer | 发送者ID |
| receiver_id | integer | 接收者ID |
| content | string | 内容 |
| is_read | boolean | 是否已读 |
| created_at | datetime | 创建时间 |

### 12.8 通知 (Notification)

| 字段 | 类型 | 描述 |
|------|------|------|
| id | integer | 通知ID |
| user_id | integer | 接收用户ID |
| type | string | 通知类型 |
| content | string | 通知内容 |
| related_id | integer | 相关ID |
| is_read | boolean | 是否已读 |
| created_at | datetime | 创建时间 |

## 13. 部署和维护

### 13.1 环境要求

- Python 3.8+
- FastAPI
- SQLAlchemy
- JWT
- 数据库 (SQLite/PostgreSQL)

### 13.2 安全建议

- 使用HTTPS保护所有API请求
- 定期更新JWT密钥
- 实施速率限制防止暴力攻击
- 对敏感数据进行加密存储
- 定期备份数据库

### 13.3 监控和日志

- 记录API访问日志
- 监控API响应时间和错误率
- 设置异常告警机制
- 定期审计用户活动日志

## 14. 总结

本API文档详细描述了驾驶员考试学习系统的所有API接口，包括认证、用户管理、题目练习、论坛交流、AI辅助学习、消息通知等功能。系统采用RESTful设计风格，使用JWT进行身份认证，提供了完整的学习和交流功能。

所有API接口均已实现并可正常使用，开发者可以根据文档进行前端开发和集成。