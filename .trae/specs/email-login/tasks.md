# AI驾考系统 - 邮箱登录功能实现计划

## [ ] Task 1: 前端登录界面更新
- **Priority**: P0
- **Depends On**: None
- **Description**: 
  - 更新登录页面输入框标签为"用户名/邮箱"
  - 更新输入框占位符为"请输入用户名或者邮箱"
  - 调整前端表单验证逻辑以支持邮箱格式
- **Acceptance Criteria Addressed**: AC-1
- **Test Requirements**:
  - `human-judgement` TR-1.1: 登录页面输入框标签显示为"用户名/邮箱"
  - `human-judgement` TR-1.2: 输入框占位符显示为"请输入用户名或者邮箱"
  - `programmatic` TR-1.3: 输入框支持输入邮箱格式
- **Notes**: 保持现有样式和动画效果

## [ ] Task 2: 后端登录服务修改
- **Priority**: P0
- **Depends On**: None
- **Description**:
  - 修改AuthService.login方法，支持通过邮箱或用户名查找用户
  - 修改AuthService.login_encrypted方法，支持通过邮箱或用户名查找用户
- **Acceptance Criteria Addressed**: AC-2, AC-3
- **Test Requirements**:
  - `programmatic` TR-2.1: 通过邮箱和正确密码登录成功
  - `programmatic` TR-2.2: 通过用户名和正确密码登录成功
  - `programmatic` TR-2.3: 错误的邮箱/用户名或密码登录失败
- **Notes**: 保持现有加密登录逻辑不变

## [ ] Task 3: 功能测试验证
- **Priority**: P1
- **Depends On**: Task 1, Task 2
- **Description**:
  - 测试邮箱登录功能
  - 测试用户名登录功能
  - 测试登录失败场景
- **Acceptance Criteria Addressed**: AC-2, AC-3, AC-4
- **Test Requirements**:
  - `programmatic` TR-3.1: 邮箱登录功能正常工作
  - `programmatic` TR-3.2: 用户名登录功能正常工作
  - `programmatic` TR-3.3: 登录失败时显示正确的错误信息
- **Notes**: 确保两种登录方式都能正常工作