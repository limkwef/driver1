# AI驾考系统 - 邮箱登录功能实现

## Overview
- **Summary**: 为前端登录界面添加邮箱登录功能，允许用户使用邮箱或用户名进行登录
- **Purpose**: 提供更灵活的登录方式，提升用户体验
- **Target Users**: 已注册并添加了邮箱的系统用户

## Goals
- 前端登录界面支持邮箱登录
- 后端API支持通过邮箱验证用户身份
- 保持现有用户名登录功能不变

## Non-Goals (Out of Scope)
- 不修改用户注册流程
- 不修改密码找回功能
- 不添加新的用户认证方式

## Background & Context
- 现有系统已支持邮箱注册和个人资料修改
- 后端数据库User模型已包含email字段且为唯一索引
- 前端登录界面目前只支持用户名登录
- 邮箱是选填字段，只有用户主动添加后才能使用邮箱登录

## Functional Requirements
- **FR-1**: 前端登录界面支持输入邮箱或用户名
- **FR-2**: 后端登录API支持通过邮箱验证用户身份
- **FR-3**: 保持现有用户名登录功能正常

## Non-Functional Requirements
- **NFR-1**: 登录响应时间不超过2秒
- **NFR-2**: 错误提示信息清晰明确

## Constraints
- **Technical**: 保持现有技术栈不变，不引入新依赖
- **Business**: 不影响现有用户的登录体验

## Assumptions
- 邮箱字段在数据库中已设置为唯一索引
- 前端表单验证逻辑需要适当调整以支持邮箱格式

## Acceptance Criteria

### AC-1: 前端界面更新
- **Given**: 用户访问登录页面
- **When**: 查看登录输入框
- **Then**: 输入框标签显示为"用户名/邮箱"，占位符显示为"请输入用户名或者邮箱"
- **Verification**: `human-judgment`

### AC-2: 邮箱登录功能
- **Given**: 用户已注册并添加了邮箱
- **When**: 在登录界面输入邮箱和正确密码
- **Then**: 登录成功并跳转到系统主页
- **Verification**: `programmatic`

### AC-3: 用户名登录功能
- **Given**: 用户使用现有用户名和密码
- **When**: 在登录界面输入用户名和正确密码
- **Then**: 登录成功并跳转到系统主页
- **Verification**: `programmatic`

### AC-4: 登录失败处理
- **Given**: 用户输入错误的邮箱/用户名或密码
- **When**: 提交登录表单
- **Then**: 显示适当的错误提示信息
- **Verification**: `programmatic`

## Open Questions
- [ ] 前端表单验证是否需要添加邮箱格式验证？