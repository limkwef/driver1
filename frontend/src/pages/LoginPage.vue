<template>
  <div class="login-container">
    <div class="background-decoration">
      <div class="decoration-circle decoration-circle-1"></div>
      <div class="decoration-circle decoration-circle-2"></div>
      <div class="decoration-circle decoration-circle-3"></div>
    </div>
    <div class="login-form animate-fade-in-up">
      <div class="logo-section">
        <q-icon name="school" size="48px" color="primary" class="logo-icon" />
        <h1 class="login-title">AI驾考系统</h1>
        <p class="login-subtitle">智能学习，轻松拿证</p>
      </div>
      <q-form @submit="handleLogin" class="q-gutter-md">
        <div class="input-group">
          <q-icon name="person" class="input-icon" color="primary" />
          <q-input
            v-model="form.username"
            label="用户名/邮箱"
            type="text"
            required
            autofocus
            :error="errors.username"
            error-message="用户名/邮箱不能为空"
            class="login-input"
            placeholder="请输入用户名或者邮箱"
            outlined
            dense
          />
        </div>
        <div class="input-group">
          <q-icon name="lock" class="input-icon" color="primary" />
          <q-input
            v-model="form.password"
            label="密码"
            type="password"
            required
            :error="errors.password"
            error-message="密码不能为空"
            class="login-input"
            placeholder="请输入密码"
            outlined
            dense
          />
        </div>
        <div class="error-message animate-fade-in" v-if="error">{{ error }}</div>
        <q-btn 
          type="submit" 
          color="primary" 
          class="login-btn full-width"
          :loading="loading"
          :disable="loading"
          size="lg"
          unelevated
        >
          <template v-slot:default>
            <q-icon name="login" class="q-mr-sm" />
            <span>登录</span>
          </template>
        </q-btn>
        <div class="register-link animate-fade-in">
          还没有账号？<router-link to="/register" class="register-link-a">立即注册</router-link>
        </div>
      </q-form>
      <div class="footer-info">
        <p class="footer-text">安全 · 智能 · 高效</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth-store'
import notificationService from '../services/notification-service'

const router = useRouter()
const authStore = useAuthStore()

const form = ref({
  username: '',
  password: ''
})

const error = ref('')
const errors = ref({
  username: false,
  password: false
})

const loading = ref(false)

const validateForm = () => {
  let isValid = true
  errors.value = {
    username: !form.value.username.trim(),
    password: !form.value.password
  }
  
  for (const key in errors.value) {
    if (errors.value[key]) {
      isValid = false
    }
  }
  
  return isValid
}

const handleLogin = async () => {
    error.value = ''
    
    // 前端验证
    if (!validateForm()) {
      error.value = '请输入用户名/邮箱和密码'
      notificationService.error('请输入用户名/邮箱和密码')
      return
    }
  
  loading.value = true
  
  try {
    await authStore.loginEncrypted(form.value)
    // 登录成功后获取用户信息
    await authStore.fetchUser()
    
    notificationService.success('登录成功，欢迎回来！')

    const tabRouteMap = {
      'home': '/',
      'questions': '/questions',
      'practice': '/practice',
      'exam': '/exam',
      'wrong-questions': '/wrong-questions',
      'favorites': '/favorites',
      'practice-history': '/practice-history',
      'exam-history': '/exam-history',
      'learning-report': '/learning-report',
      'forum': '/forum',
      'my-posts': '/forum/my-posts',
      'my-comments': '/forum/my-comments'
    }

    const targetRoute = tabRouteMap[authStore.activeTab] || '/'
    router.push(targetRoute)
  } catch (err) {
    // 确保 error.value 是字符串
    let errorMessage = '登录失败，请检查用户名和密码'
    if (typeof err === 'string') {
      errorMessage = err
    } else if (err.message) {
      errorMessage = err.message
    } else if (err.response?.data?.detail) {
      errorMessage = err.response.data.detail
    }
    error.value = errorMessage
    notificationService.error(errorMessage)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background-image: url('/images/login-bg.png');
  background-size: cover;
  background-position: center;
  background-repeat: no-repeat;
  position: relative;
  overflow: hidden;
}

/* 暗色遮罩层 - 增强超跑背景的质感 */
.login-container::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, rgba(10, 20, 40, 0.85) 0%, rgba(20, 30, 60, 0.75) 50%, rgba(30, 20, 50, 0.8) 100%);
  z-index: 1;
}

/* 电光蓝氛围光效 */
.login-container::after {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: 
    radial-gradient(ellipse at 20% 80%, rgba(0, 150, 255, 0.15) 0%, transparent 50%),
    radial-gradient(ellipse at 80% 20%, rgba(150, 0, 255, 0.1) 0%, transparent 50%);
  z-index: 2;
  pointer-events: none;
}

/* 背景装饰 - 霓虹灯光效果 */
.background-decoration {
  position: absolute;
  width: 100%;
  height: 100%;
  top: 0;
  left: 0;
  pointer-events: none;
  z-index: 3;
}

.decoration-circle {
  position: absolute;
  border-radius: 50%;
  filter: blur(60px);
  animation: neonPulse 4s ease-in-out infinite;
}

.decoration-circle-1 {
  width: 400px;
  height: 400px;
  background: radial-gradient(circle, rgba(0, 150, 255, 0.3) 0%, transparent 70%);
  top: -100px;
  right: -100px;
  animation-delay: 0s;
}

.decoration-circle-2 {
  width: 300px;
  height: 300px;
  background: radial-gradient(circle, rgba(150, 0, 255, 0.25) 0%, transparent 70%);
  bottom: -50px;
  left: -50px;
  animation-delay: 1.5s;
}

.decoration-circle-3 {
  width: 250px;
  height: 250px;
  background: radial-gradient(circle, rgba(0, 200, 255, 0.2) 0%, transparent 70%);
  top: 50%;
  right: 10%;
  animation-delay: 3s;
}

@keyframes neonPulse {
  0%, 100% {
    opacity: 0.6;
    transform: scale(1);
  }
  50% {
    opacity: 1;
    transform: scale(1.1);
  }
}

/* 登录卡片 - 半透明白色带微发光 */
.login-form {
  width: 100%;
  max-width: 420px;
  padding: 3rem;
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  border-radius: 24px;
  border: 1px solid rgba(255, 255, 255, 0.15);
  box-shadow: 
    0 25px 80px rgba(0, 0, 0, 0.5),
    inset 0 1px 0 rgba(255, 255, 255, 0.1),
    0 0 40px rgba(0, 150, 255, 0.1);
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  z-index: 10;
}

.login-form:hover {
  box-shadow: 
    0 30px 100px rgba(0, 0, 0, 0.6),
    inset 0 1px 0 rgba(255, 255, 255, 0.15),
    0 0 60px rgba(0, 150, 255, 0.2);
  transform: translateY(-5px);
  border-color: rgba(255, 255, 255, 0.25);
}

/* Logo区域 */
.logo-section {
  text-align: center;
  margin-bottom: 2.5rem;
  animation: fadeInDown 0.8s ease;
}

.logo-icon {
  margin-bottom: 1rem;
  color: #00c6ff !important;
  filter: drop-shadow(0 0 20px rgba(0, 198, 255, 0.5));
  animation: iconGlow 3s ease-in-out infinite;
}

@keyframes iconGlow {
  0%, 100% {
    filter: drop-shadow(0 0 20px rgba(0, 198, 255, 0.5));
  }
  50% {
    filter: drop-shadow(0 0 30px rgba(0, 198, 255, 0.8));
  }
}

@keyframes pulse {
  0%, 100% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.1);
  }
}

.login-title {
  margin: 0 0 0.5rem 0;
  font-size: 2rem;
  font-weight: 700;
  background: linear-gradient(135deg, #00c6ff 0%, #0072ff 50%, #9d4edd 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  letter-spacing: 2px;
  text-shadow: 0 0 30px rgba(0, 198, 255, 0.3);
}

.login-subtitle {
  margin: 0;
  color: rgba(255, 255, 255, 0.6);
  font-size: 0.95rem;
  font-weight: 300;
  letter-spacing: 3px;
}

/* 输入框组 */
.input-group {
  position: relative;
  margin-bottom: 1.5rem;
  display: flex;
  align-items: center;
}

.input-icon {
  position: absolute;
  left: 16px;
  z-index: 2;
  transition: all 0.3s ease;
  color: rgba(255, 255, 255, 0.5) !important;
}

.login-input {
  padding: 0.4rem 0.4rem 0.4rem 3.5rem;
  /*上 右 下 左*/
  width: 100%;
  transition: all 0.3s ease;
  border-radius: 14px;
  font-size: 1rem;
  background: rgba(255, 255, 255, 0.05) !important;
  border: 1px solid rgba(255, 255, 255, 0.1) !important;
  color: white !important;
}

.login-input :deep(.q-field__label) {
  border-radius: 14px;
  padding-bottom: 6px !important; /* 把默认的大间距改小，数值越小越贴近下边线 */
  padding-top: 6px !important;
  color: rgba(255, 255, 255, 0.5) !important;
}

.login-input :deep(.q-field__native) {
  color: white !important;
}

.login-input:hover {
  background: rgba(255, 255, 255, 0.08) !important;
  border-color: rgba(0, 198, 255, 0.3) !important;
  box-shadow: 0 0 20px rgba(0, 198, 255, 0.1);
}

.login-input:focus-within {
  background: rgba(255, 255, 255, 0.1) !important;
  border-color: rgba(0, 198, 255, 0.5) !important;
  box-shadow: 0 0 30px rgba(0, 198, 255, 0.2);
  transform: translateY(-2px);
}

.input-group:hover .input-icon {
  color: #00c6ff !important;
  transform: scale(1.1);
  filter: drop-shadow(0 0 10px rgba(0, 198, 255, 0.5));
}

/* 错误信息 */
.error-message {
  color: #ff6b6b;
  margin-bottom: 1.5rem;
  text-align: center;
  padding: 1rem;
  background: rgba(255, 107, 107, 0.1);
  border-radius: 12px;
  border: 1px solid rgba(255, 107, 107, 0.2);
  animation: shake 0.5s ease;
  font-weight: 500;
  backdrop-filter: blur(10px);
}

/* 登录按钮 - 深海蓝渐变带微立体 */
.login-btn {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  border-radius: 14px;
  padding: 1rem;
  font-weight: 600;
  font-size: 1.1rem;
  margin-top: 1.5rem;
  background: linear-gradient(135deg, #0072ff 0%, #00c6ff 100%) !important;
  border: 1px solid rgba(0, 198, 255, 0.3) !important;
  box-shadow: 
    0 8px 25px rgba(0, 114, 255, 0.4),
    inset 0 1px 0 rgba(255, 255, 255, 0.2),
    0 0 20px rgba(0, 198, 255, 0.2);
  position: relative;
  overflow: hidden;
}

.login-btn::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
  transition: left 0.5s;
}

.login-btn:hover:not(:disabled) {
  transform: translateY(-3px);
  box-shadow: 
    0 12px 35px rgba(0, 114, 255, 0.5),
    inset 0 1px 0 rgba(255, 255, 255, 0.3),
    0 0 30px rgba(0, 198, 255, 0.3);
}

.login-btn:hover:not(:disabled)::before {
  left: 100%;
}

.login-btn:active:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 
    0 4px 15px rgba(0, 114, 255, 0.4),
    inset 0 1px 0 rgba(255, 255, 255, 0.2),
    0 0 15px rgba(0, 198, 255, 0.2);
}

/* 注册链接 */
.register-link {
  margin-top: 2rem;
  text-align: center;
  color: rgba(255, 255, 255, 0.5);
  font-size: 0.95rem;
}

.register-link-a {
  color: #00c6ff;
  text-decoration: none;
  font-weight: 600;
  transition: all 0.3s ease;
  position: relative;
  padding: 0.25rem 0.5rem;
  border-radius: 6px;
}

.register-link-a:hover {
  color: #ffffff;
  text-decoration: none;
  background: rgba(0, 198, 255, 0.2);
  box-shadow: 0 0 15px rgba(0, 198, 255, 0.3);
}

/* 底部信息 */
.footer-info {
  margin-top: 2.5rem;
  text-align: center;
  padding-top: 1.5rem;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.footer-text {
  margin: 0;
  color: rgba(255, 255, 255, 0.4);
  font-size: 0.85rem;
  font-weight: 400;
  letter-spacing: 3px;
}

.full-width {
  width: 100%;
}

/* 动画效果 */
@keyframes shake {
  0%, 100% {
    transform: translateX(0);
  }
  25% {
    transform: translateX(-5px);
  }
  75% {
    transform: translateX(5px);
  }
}

@keyframes fadeInDown {
  from {
    opacity: 0;
    transform: translateY(-30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.animate-fade-in-up {
  animation: fadeInUp 0.8s ease;
}

/* 响应式调整 */
@media (max-width: 480px) {
  .login-form {
    padding: 2rem;
    margin: 1rem;
    max-width: calc(100% - 2rem);
  }
  
  .login-title {
    font-size: 1.75rem;
  }
  
  .logo-icon {
    size: 40px;
  }
  
  .decoration-circle-1 {
    width: 200px;
    height: 200px;
  }
  
  .decoration-circle-2 {
    width: 150px;
    height: 150px;
  }
  
  .decoration-circle-3 {
    width: 100px;
    height: 100px;
  }
}
</style>
