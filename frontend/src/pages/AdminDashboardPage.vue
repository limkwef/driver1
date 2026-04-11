<template>
  <q-page class="admin-dashboard-page">
    <div class="dashboard-container">
      <div class="header">
        <h1>管理员仪表盘</h1>
        <p class="subtitle">系统概览</p>
      </div>

      <div class="stats-grid">
        <q-card class="stat-card">
          <div class="stat-icon user-icon">
            <q-icon name="people" size="40px" />
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ dashboard.total_users }}</div>
            <div class="stat-label">总用户数</div>
          </div>
        </q-card>

        <q-card class="stat-card">
          <div class="stat-icon active-icon">
            <q-icon name="how_to_reg" size="40px" />
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ dashboard.active_users }}</div>
            <div class="stat-label">活跃用户</div>
          </div>
        </q-card>

        <q-card class="stat-card">
          <div class="stat-icon admin-icon">
            <q-icon name="admin_panel_settings" size="40px" />
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ dashboard.admin_users }}</div>
            <div class="stat-label">管理员</div>
          </div>
        </q-card>

        <q-card class="stat-card">
          <div class="stat-icon post-icon">
            <q-icon name="article" size="40px" />
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ dashboard.total_posts }}</div>
            <div class="stat-label">帖子总数</div>
          </div>
        </q-card>
      </div>

      <div class="quick-actions">
        <q-btn
          color="primary"
          icon="people"
          label="用户管理"
          @click="goToUserManagement"
          class="action-btn"
        />
        <q-btn
          color="secondary"
          icon="article"
          label="帖子管理"
          @click="goToPostManagement"
          class="action-btn"
        />
      </div>
    </div>
  </q-page>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from 'src/stores/auth-store'
import adminService from 'src/services/admin-service'

const router = useRouter()
const authStore = useAuthStore()

const dashboard = ref({
  total_users: 0,
  active_users: 0,
  admin_users: 0,
  total_posts: 0
})

const loadDashboard = async () => {
  try {
    const response = await adminService.getDashboard()
    dashboard.value = response.data
  } catch (error) {
    console.error('加载仪表盘数据失败:', error)
  }
}

const goToUserManagement = () => {
  router.push('/admin/users')
}

const goToPostManagement = () => {
  router.push('/admin/posts')
}

onMounted(async () => {
  await authStore.fetchUser()
  if (!authStore.isAdmin) {
    router.push('/')
    return
  }
  loadDashboard()
})
</script>

<style scoped>
.admin-dashboard-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.dashboard-container {
  max-width: 1200px;
  margin: 0 auto;
}

.header {
  text-align: center;
  color: white;
  margin-bottom: 30px;
}

.header h1 {
  font-size: 32px;
  font-weight: bold;
  margin: 0;
}

.subtitle {
  font-size: 16px;
  opacity: 0.9;
  margin-top: 10px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.stat-card {
  display: flex;
  align-items: center;
  padding: 20px;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  transition: transform 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-5px);
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 20px;
}

.user-icon {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.active-icon {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  color: white;
}

.admin-icon {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  color: white;
}

.post-icon {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
  color: white;
}

.stat-content {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #333;
}

.stat-label {
  font-size: 14px;
  color: #666;
  margin-top: 5px;
}

.quick-actions {
  display: flex;
  justify-content: center;
  gap: 20px;
}

.action-btn {
  min-width: 150px;
  height: 50px;
  font-size: 16px;
}
</style>
