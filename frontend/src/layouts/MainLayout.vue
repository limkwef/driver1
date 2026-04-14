<template>
  <q-layout view="lHh Lpr lFf">
    <q-header elevated class="desktop-header">
      <q-toolbar>
        <q-btn flat dense round icon="menu" aria-label="Menu" @click="toggleLeftDrawer" />

        <q-toolbar-title> AI驾考助手 </q-toolbar-title>

        <div class="header-actions">
          <template v-if="!isAuthenticated">
            <q-btn flat label="登录" to="/login" />
            <q-btn flat label="注册" to="/register" color="primary" />
          </template>
          <template v-else>
            <q-btn
              flat
              icon="smart_toy"
              label="AI"
              color="primary"
              @click="toggleAIChat"
              class="q-mr-sm"
            />
            <NotificationIcon class="q-mr-sm" />
            <MessageIcon class="q-mr-sm" />
            <q-btn
              flat
              icon="brightness_high"
              label="夜间模式"
              @click="toggleDarkMode"
              class="q-mr-sm"
            />
            <q-btn-dropdown flat icon="person" label="个人中心">
              <q-list>
                <q-item clickable v-ripple to="/profile">
                  <q-item-section avatar>
                    <q-icon name="account_circle" />
                  </q-item-section>
                  <q-item-section>
                    <q-item-label>个人信息</q-item-label>
                  </q-item-section>
                </q-item>
                <q-item clickable v-ripple to="/forum/my-following">
                  <q-item-section avatar>
                    <q-icon name="people" />
                  </q-item-section>
                  <q-item-section>
                    <q-item-label>我的关注</q-item-label>
                  </q-item-section>
                </q-item>
                <q-item clickable v-ripple to="/forum/my-followers">
                  <q-item-section avatar>
                    <q-icon name="group_add" />
                  </q-item-section>
                  <q-item-section>
                    <q-item-label>我的粉丝</q-item-label>
                  </q-item-section>
                </q-item>
                <q-item v-if="authStore.user && authStore.user.role === 'admin'" clickable v-ripple to="/admin/dashboard">
                  <q-item-section avatar>
                    <q-icon name="settings" />
                  </q-item-section>
                  <q-item-section>
                    <q-item-label>管理员控制台</q-item-label>
                  </q-item-section>
                </q-item>
                <q-separator />
                <q-item clickable v-ripple @click="logout">
                  <q-item-section avatar>
                    <q-icon name="logout" />
                  </q-item-section>
                  <q-item-section>
                    <q-item-label>退出登录</q-item-label>
                  </q-item-section>
                </q-item>
              </q-list>
            </q-btn-dropdown>
          </template>
        </div>
      </q-toolbar>
    </q-header>

    <!-- 移动端顶部导航 -->
    <q-header elevated class="mobile-header" collapsed>
      <q-toolbar>
        <q-btn flat dense round icon="menu" aria-label="Menu" @click="toggleLeftDrawer" />
        <q-toolbar-title> AI驾考助手 </q-toolbar-title>
        <div class="mobile-header-actions" v-if="isAuthenticated">
          <q-btn flat dense round icon="brightness_high" aria-label="夜间模式" @click="toggleDarkMode" class="q-mr-sm" />
          <q-btn flat dense round icon="person" @click="toggleRightDrawer" />
        </div>
      </q-toolbar>
    </q-header>

    <q-drawer v-model="leftDrawerOpen" show-if-above bordered>
      <q-list>
        <q-item-label header class="text-h6 text-primary">
          AI 驾考系统
        </q-item-label>

        <q-separator />

        <template v-if="isAuthenticated">
          <q-item-label header class="text-weight-bold">
            📚 核心学习
          </q-item-label>

          <q-item clickable v-ripple to="/questions" active-class="bg-primary text-white">
            <q-item-section avatar>
              <q-icon name="library_books" />
            </q-item-section>
            <q-item-section>
              <q-item-label>题库</q-item-label>
            </q-item-section>
          </q-item>

          <q-item clickable v-ripple to="/practice" active-class="bg-primary text-white">
            <q-item-section avatar>
              <q-icon name="edit_note" />
            </q-item-section>
            <q-item-section>
              <q-item-label>练习</q-item-label>
            </q-item-section>
          </q-item>

          <q-item clickable v-ripple to="/exam" active-class="bg-primary text-white">
            <q-item-section avatar>
              <q-icon name="quiz" />
            </q-item-section>
            <q-item-section>
              <q-item-label>模拟考试</q-item-label>
            </q-item-section>
          </q-item>

          <q-separator class="q-my-md" />

          <q-item-label header class="text-weight-bold">
            📊 学习辅助
          </q-item-label>

          <q-item clickable v-ripple to="/wrong-questions" active-class="bg-primary text-white">
            <q-item-section avatar>
              <q-icon name="error_outline" />
            </q-item-section>
            <q-item-section>
              <q-item-label>错题本</q-item-label>
            </q-item-section>
          </q-item>

          <q-item clickable v-ripple to="/favorites" active-class="bg-primary text-white">
            <q-item-section avatar>
              <q-icon name="star_outline" />
            </q-item-section>
            <q-item-section>
              <q-item-label>收藏夹</q-item-label>
            </q-item-section>
          </q-item>

          <q-item clickable v-ripple to="/practice-history" active-class="bg-primary text-white">
            <q-item-section avatar>
              <q-icon name="history" />
            </q-item-section>
            <q-item-section>
              <q-item-label>练习记录</q-item-label>
            </q-item-section>
          </q-item>

          <q-item clickable v-ripple to="/exam-history" active-class="bg-primary text-white">
            <q-item-section avatar>
              <q-icon name="assignment" />
            </q-item-section>
            <q-item-section>
              <q-item-label>考试记录</q-item-label>
            </q-item-section>
          </q-item>

          <q-item clickable v-ripple to="/learning-report" active-class="bg-primary text-white">
            <q-item-section avatar>
              <q-icon name="insights" />
            </q-item-section>
            <q-item-section>
              <q-item-label>学习报告</q-item-label>
            </q-item-section>
          </q-item>

          <q-separator class="q-my-md" />

          <q-item-label header class="text-weight-bold">
            💬 社区互动
          </q-item-label>

          <q-item clickable v-ripple to="/forum" active-class="bg-primary text-white">
            <q-item-section avatar>
              <q-icon name="forum" />
            </q-item-section>
            <q-item-section>
              <q-item-label>论坛</q-item-label>
            </q-item-section>
          </q-item>

          <q-item clickable v-ripple to="/forum/my-posts" active-class="bg-primary text-white">
            <q-item-section avatar>
              <q-icon name="article" />
            </q-item-section>
            <q-item-section>
              <q-item-label>我的帖子</q-item-label>
            </q-item-section>
          </q-item>

          <q-item clickable v-ripple to="/forum/my-comments" active-class="bg-primary text-white">
            <q-item-section avatar>
              <q-icon name="comment" />
            </q-item-section>
            <q-item-section>
              <q-item-label>我的评论</q-item-label>
            </q-item-section>
          </q-item>

          <q-item clickable v-ripple to="/forum/my-following" active-class="bg-primary text-white">
            <q-item-section avatar>
              <q-icon name="people" />
            </q-item-section>
            <q-item-section>
              <q-item-label>我的关注</q-item-label>
            </q-item-section>
          </q-item>

          <q-item clickable v-ripple to="/forum/my-followers" active-class="bg-primary text-white">
            <q-item-section avatar>
              <q-icon name="group_add" />
            </q-item-section>
            <q-item-section>
              <q-item-label>我的粉丝</q-item-label>
            </q-item-section>
          </q-item>

          <q-item clickable v-ripple to="/messages" active-class="bg-primary text-white">
            <q-item-section avatar>
              <q-icon name="chat" />
            </q-item-section>
            <q-item-section>
              <q-item-label>私信</q-item-label>
            </q-item-section>
          </q-item>

          <q-separator class="q-my-md" />

          <q-item-label header class="text-weight-bold" v-if="authStore.user && authStore.user.role === 'admin'">
            ⚙️ 管理功能
          </q-item-label>

          <q-item clickable v-ripple to="/admin/dashboard" active-class="bg-primary text-white" v-if="authStore.user && authStore.user.role === 'admin'">
            <q-item-section avatar>
              <q-icon name="settings" />
            </q-item-section>
            <q-item-section>
              <q-item-label>管理员控制台</q-item-label>
            </q-item-section>
          </q-item>

          <q-item clickable v-ripple to="/admin/users" active-class="bg-primary text-white" v-if="authStore.user && authStore.user.role === 'admin'">
            <q-item-section avatar>
              <q-icon name="people" />
            </q-item-section>
            <q-item-section>
              <q-item-label>用户管理</q-item-label>
            </q-item-section>
          </q-item>

          <q-item clickable v-ripple to="/admin/posts" active-class="bg-primary text-white" v-if="authStore.user && authStore.user.role === 'admin'">
            <q-item-section avatar>
              <q-icon name="article" />
            </q-item-section>
            <q-item-section>
              <q-item-label>帖子管理</q-item-label>
            </q-item-section>
          </q-item>
        </template>

        <template v-else>
          <q-item clickable v-ripple to="/login">
            <q-item-section avatar>
              <q-icon name="login" />
            </q-item-section>
            <q-item-section>
              <q-item-label>登录</q-item-label>
            </q-item-section>
          </q-item>

          <q-item clickable v-ripple to="/register">
            <q-item-section avatar>
              <q-icon name="person_add" />
            </q-item-section>
            <q-item-section>
              <q-item-label>注册</q-item-label>
            </q-item-section>
          </q-item>
        </template>
      </q-list>
    </q-drawer>

    <!-- 移动端右侧抽屉 -->
    <q-drawer
      v-model="rightDrawerOpen"
      side="right"
      show-if-above
      bordered
      v-if="isAuthenticated"
    >
      <q-list>
        <q-item-label header class="text-h6 text-primary">
          个人中心
        </q-item-label>
        <q-separator />
        <q-item clickable v-ripple to="/profile">
          <q-item-section avatar>
            <q-icon name="account_circle" />
          </q-item-section>
          <q-item-section>
            <q-item-label>个人信息</q-item-label>
          </q-item-section>
        </q-item>
        <q-item clickable v-ripple to="/forum/my-following">
          <q-item-section avatar>
            <q-icon name="people" />
          </q-item-section>
          <q-item-section>
            <q-item-label>我的关注</q-item-label>
          </q-item-section>
        </q-item>
        <q-item clickable v-ripple to="/forum/my-followers">
          <q-item-section avatar>
            <q-icon name="group_add" />
          </q-item-section>
          <q-item-section>
            <q-item-label>我的粉丝</q-item-label>
          </q-item-section>
        </q-item>
        <q-item clickable v-ripple to="/notifications">
          <q-item-section avatar>
            <q-icon name="notifications" />
          </q-item-section>
          <q-item-section>
            <q-item-label>通知</q-item-label>
          </q-item-section>
        </q-item>
        <q-item clickable v-ripple to="/messages">
          <q-item-section avatar>
            <q-icon name="chat" />
          </q-item-section>
          <q-item-section>
            <q-item-label>私信</q-item-label>
          </q-item-section>
        </q-item>
        <q-item v-if="authStore.user && authStore.user.role === 'admin'" clickable v-ripple to="/admin/dashboard">
          <q-item-section avatar>
            <q-icon name="settings" />
          </q-item-section>
          <q-item-section>
            <q-item-label>管理员控制台</q-item-label>
          </q-item-section>
        </q-item>
        <q-separator />
        <q-item clickable v-ripple @click="logout">
          <q-item-section avatar>
            <q-icon name="logout" />
          </q-item-section>
          <q-item-section>
            <q-item-label>退出登录</q-item-label>
          </q-item-section>
        </q-item>
      </q-list>
    </q-drawer>

    <q-page-container>
      <router-view v-slot="{ Component }">
        <transition name="page" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </q-page-container>

    <!-- 移动端底部导航栏 -->
    <q-footer elevated class="mobile-footer" v-if="isAuthenticated">
      <q-tabs
        v-model="activeTab"
        align="justify"
        indicator-color="primary"
        class="mobile-tabs"
      >
        <q-tab
          name="home"
          icon="home"
          label="首页"
          @click="navigateTo('/')"
          class="mobile-tab-item"
        />
        <q-tab
          name="questions"
          icon="library_books"
          label="题库"
          @click="navigateTo('/questions')"
          class="mobile-tab-item"
        />
        <q-tab
          name="practice"
          icon="edit_note"
          label="练习"
          @click="navigateTo('/practice')"
          class="mobile-tab-item"
        />
        <q-tab
          name="exam"
          icon="quiz"
          label="考试"
          @click="navigateTo('/exam')"
          class="mobile-tab-item"
        />
        <q-tab
          name="forum"
          icon="forum"
          label="论坛"
          @click="navigateTo('/forum')"
          class="mobile-tab-item"
        />
      </q-tabs>
    </q-footer>

    <AIAssistant />
  </q-layout>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '../stores/auth-store'
import { useAIAssistantStore } from '../stores/ai-assistant-store'
import { useQuasar } from 'quasar'
import AIAssistant from '../components/AIAssistant.vue'
import NotificationIcon from '../components/NotificationIcon.vue'
import MessageIcon from '../components/MessageIcon.vue'

const $q = useQuasar()

const authStore = useAuthStore()
const aiStore = useAIAssistantStore()
const router = useRouter()
const route = useRoute()
const isAuthenticated = computed(() => authStore.isAuthenticated)

const logout = () => {
  authStore.logout()
  router.push('/login')
}

const leftDrawerOpen = ref(false)
const rightDrawerOpen = ref(false)
const activeTab = ref('home')

// 初始化时根据当前路由设置activeTab
const initActiveTab = () => {
  const currentPath = route.path
  const tabMap = [
    { path: '/forum/my-posts', tab: 'forum' },
    { path: '/forum/my-comments', tab: 'forum' },
    { path: '/forum/my-following', tab: 'forum' },
    { path: '/forum/my-followers', tab: 'forum' },
    { path: '/forum', tab: 'forum' },
    { path: '/questions', tab: 'questions' },
    { path: '/practice', tab: 'practice' },
    { path: '/exam', tab: 'exam' },
    { path: '/wrong-questions', tab: 'wrong-questions' },
    { path: '/favorites', tab: 'favorites' },
    { path: '/practice-history', tab: 'practice-history' },
    { path: '/exam-history', tab: 'exam-history' },
    { path: '/learning-report', tab: 'learning-report' },
    { path: '/', tab: 'home' }
  ]

  for (const { path, tab } of tabMap) {
    if (currentPath === path || currentPath.startsWith(path + '/')) {
      authStore.setActiveTab(tab)
      activeTab.value = tab
      return
    }
  }
}

// 初始化
initActiveTab()

// 页面加载时获取用户信息
if (isAuthenticated.value) {
  authStore.fetchUser().catch(error => {
    console.error('获取用户信息失败:', error)
  })
}

function toggleLeftDrawer() {
  leftDrawerOpen.value = !leftDrawerOpen.value
}

function toggleRightDrawer() {
  rightDrawerOpen.value = !rightDrawerOpen.value
}

function toggleAIChat() {
  if (aiStore.isOpen) {
    aiStore.closeChat()
  } else {
    aiStore.openChat()
  }
}

function toggleDarkMode() {
  $q.dark.toggle()
  // 保存主题设置到本地存储
  localStorage.setItem('darkMode', $q.dark.isActive ? 'true' : 'false')
}

// 初始化时加载保存的主题设置
onMounted(() => {
  const savedDarkMode = localStorage.getItem('darkMode')
  if (savedDarkMode) {
    $q.dark.set(savedDarkMode === 'true')
  }
})

// 导航函数
function navigateTo(path) {
  router.push(path)
}

watch(() => route.path, (newPath) => {
  // 按路径长度降序排序，确保最长路径优先匹配
  const tabMap = [
    { path: '/forum/my-posts', tab: 'forum' },
    { path: '/forum/my-comments', tab: 'forum' },
    { path: '/forum/my-following', tab: 'forum' },
    { path: '/forum/my-followers', tab: 'forum' },
    { path: '/forum', tab: 'forum' },
    { path: '/questions', tab: 'questions' },
    { path: '/practice', tab: 'practice' },
    { path: '/exam', tab: 'exam' },
    { path: '/wrong-questions', tab: 'wrong-questions' },
    { path: '/favorites', tab: 'favorites' },
    { path: '/practice-history', tab: 'practice-history' },
    { path: '/exam-history', tab: 'exam-history' },
    { path: '/learning-report', tab: 'learning-report' },
    { path: '/', tab: 'home' }
  ]

  for (const { path, tab } of tabMap) {
    if (newPath === path || newPath.startsWith(path + '/')) {
      authStore.setActiveTab(tab)
      activeTab.value = tab
      return
    }
  }
})
</script>

<style scoped>
.header-actions {
  display: flex;
  gap: 10px;
}

.mobile-header-actions {
  display: flex;
  align-items: center;
  gap: 5px;
}

/* 页面过渡动画 */
.page-enter-active,
.page-leave-active {
  transition: all 0.3s ease;
}

.page-enter-from {
  opacity: 0;
  transform: translateX(20px);
}

.page-leave-to {
  opacity: 0;
  transform: translateX(-20px);
}

/* 导航抽屉动画 */
.q-drawer {
  transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

/* 按钮悬停效果 */
.q-btn {
  transition: all 0.2s ease;
}

.q-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
}

/* 导航项动画 */
.q-item {
  transition: all 0.2s ease;
}

.q-item:hover {
  background-color: rgba(25, 118, 210, 0.1) !important;
  transform: translateX(4px);
}

.q-item.active {
  transition: all 0.2s ease;
}

/* 移动端底部导航栏 */
.mobile-footer {
  background: linear-gradient(135deg, #1976d2, #2196f3);
  box-shadow: 0 -2px 15px rgba(0, 0, 0, 0.15);
  border-top: 1px solid rgba(255, 255, 255, 0.2);
  animation: slideUp 0.5s ease;
}

.mobile-tabs {
  width: 100% !important;
  height: 100% !important;
  margin: 0 !important;
  padding: 0 !important;
}

.mobile-tab-item {
  flex: 1 !important;
  min-width: 0 !important;
  transition: all 0.3s ease;
  color: rgba(255, 255, 255, 0.7);
  position: relative;
}

.mobile-tab-item:hover {
  color: rgba(255, 255, 255, 0.9);
  transform: translateY(-2px);
}

.mobile-tab-item.q-tab--active {
  color: white !important;
  transform: translateY(-4px);
}

.mobile-tab-item.q-tab--active::after {
  content: '';
  position: absolute;
  top: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 40px;
  height: 3px;
  background-color: currentColor;
  border-radius: 0 0 10px 10px;
  animation: tabIndicator 0.3s ease;
}

.q-tab__label {
  font-size: 0.75rem;
  margin-top: 4px;
  font-weight: 500;
}

.q-tab__icon {
  font-size: 1.35rem;
  transition: all 0.3s ease;
}

.mobile-tab-item.q-tab--active .q-tab__icon {
  transform: scale(1.1);
}

/* 头部动画 */
.q-header {
  transition: all 0.3s ease;
}

.desktop-header {
  background: linear-gradient(135deg, #1976d2, #2196f3);
  color: white;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  animation: slideDown 0.5s ease;
}

.mobile-header {
  background: linear-gradient(135deg, #1976d2, #2196f3);
  color: white;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  animation: slideDown 0.5s ease;
  border-bottom: 1px solid rgba(255, 255, 255, 0.2);
}

/* 深色主题样式 */
body.dark .desktop-header,
body.dark .mobile-header {
  background: linear-gradient(135deg, #1a237e, #283593);
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.3);
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

body.dark .mobile-footer {
  background: linear-gradient(135deg, #1a237e, #283593);
  box-shadow: 0 -2px 15px rgba(0, 0, 0, 0.3);
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

body.dark .q-drawer {
  background-color: #121212;
  color: #e0e0e0;
}

body.dark .q-item:hover {
  background-color: rgba(25, 118, 210, 0.2) !important;
}

body.dark .q-item.active {
  background-color: rgba(25, 118, 210, 0.3) !important;
  color: #bbdefb;
}

/* 动画效果 */
@keyframes slideUp {
  from {
    transform: translateY(100%);
    opacity: 0;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}

@keyframes slideDown {
  from {
    transform: translateY(-100%);
    opacity: 0;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}

@keyframes tabIndicator {
  from {
    width: 0;
    opacity: 0;
  }
  to {
    width: 40px;
    opacity: 1;
  }
}

/* 响应式布局 */
@media (max-width: 1024px) {
  .desktop-header {
    display: none;
  }

  .mobile-header {
    display: flex;
  }

  .mobile-footer {
    display: flex !important;
    position: fixed;
    bottom: 0;
    left: 0;
    right: 0;
    z-index: 999;
    height: 65px;
    margin: 0;
    padding: 0;
  }

  .q-page-container {
    padding-bottom: 65px; /* 为底部导航栏留出空间 */
  }

  /* 移动端抽屉样式 */
  .q-drawer {
    width: 85%;
    max-width: 300px;
  }
}

@media (min-width: 1025px) {
  .desktop-header {
    display: flex;
  }

  .mobile-header {
    display: none;
  }

  .mobile-footer {
    display: none !important;
  }

  .q-page-container {
    padding-bottom: 0;
  }
}

/* 小屏幕设备调整 */
@media (max-width: 480px) {
  .mobile-footer {
    height: 60px;
  }

  .q-tab__label {
    font-size: 0.7rem;
  }

  .q-tab__icon {
    font-size: 1.25rem;
  }

  .q-page-container {
    padding-bottom: 60px;
  }
}
</style>
