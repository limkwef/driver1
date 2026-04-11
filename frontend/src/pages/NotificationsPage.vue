<template>
  <q-page class="notifications-page">
    <q-card class="q-mb-lg">
      <q-card-section>
        <div class="text-h5 font-bold">通知中心</div>
        <div class="text-caption text-gray-500">{{ unreadCount }} 条未读通知</div>
      </q-card-section>
      <q-card-actions>
        <q-btn v-if="unreadCount > 0" color="primary" @click="markAllAsRead">
          标记全部已读
        </q-btn>
        <q-btn color="secondary" @click="refreshNotifications">
          刷新
        </q-btn>
      </q-card-actions>
    </q-card>

    <div v-if="loading" class="text-center py-10">
      <q-spinner size="40px" />
      <div class="mt-4 text-gray-500">加载中...</div>
    </div>

    <div v-else-if="notifications.length === 0" class="text-center py-10">
      <q-icon name="notifications_off" size="64px" color="gray" />
      <div class="mt-4 text-gray-500">暂无通知</div>
    </div>

    <q-list v-else>
      <q-item
        v-for="notification in notifications"
        :key="notification.id"
        class="q-mb-2"
        :class="{ 'bg-blue-50': !notification.is_read }"
      >
        <q-item-section avatar>
          <q-avatar :color="getNotificationColor(notification.type)" text-color="white">
            <q-icon :name="getNotificationIcon(notification.type)" />
          </q-avatar>
        </q-item-section>
        <q-item-section>
          <q-item-label :class="{ 'font-medium': !notification.is_read }" @click="viewNotification(notification)">
            {{ notification.title }}
          </q-item-label>
          <q-item-label caption v-if="notification.content">
            {{ notification.content }}
          </q-item-label>
          <q-item-label caption>
            {{ formatTime(notification.created_at) }}
          </q-item-label>
        </q-item-section>
        <q-item-section side>
          <q-btn-group>
            <q-btn
              v-if="!notification.is_read"
              size="sm"
              color="primary"
              @click="markAsRead(notification.id)"
            >
              标记已读
            </q-btn>
            <q-btn size="sm" color="negative" @click="deleteNotification(notification.id)">
              删除
            </q-btn>
          </q-btn-group>
        </q-item-section>
      </q-item>
    </q-list>

    <div v-if="notifications.length > 0" class="text-center mt-6">
      <q-pagination
        v-model="page"
        :max="Math.ceil(total / pageSize)"
        :min="1"
        @update:model-value="handlePageChange"
        class="flex justify-center"
      />
    </div>
  </q-page>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth-store'
import api from '../services/api-service'
import notificationService from '../services/notification-service'

const authStore = useAuthStore()
const router = useRouter()
const notifications = ref([])
const loading = ref(false)
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)
const unreadCount = ref(0)

const getNotifications = async () => {
  if (!authStore.isAuthenticated) return
  
  loading.value = true
  try {
    const response = await api.getWithCache('/notifications', {
      params: {
        page: page.value,
        page_size: pageSize.value
      },
      headers: {
        Authorization: `Bearer ${authStore.token}`
      }
    })
    notifications.value = response.data.items
    total.value = response.data.total
    unreadCount.value = response.data.unread_count
  } catch (error) {
    console.error('获取通知失败:', error)
    notificationService.error('获取通知失败')
  } finally {
    loading.value = false
  }
}

const getNotificationColor = (type) => {
  const colors = {
    comment: 'blue',
    like: 'green',
    follow: 'purple',
    reply: 'amber'
  }
  return colors[type] || 'gray'
}

const getNotificationIcon = (type) => {
  const icons = {
    comment: 'comment',
    like: 'favorite',
    follow: 'person_add',
    reply: 'reply'
  }
  return icons[type] || 'notifications'
}

const formatTime = (time) => {
  const date = new Date(time)
  const now = new Date()
  const diff = now - date

  if (diff < 60000) {
    return '刚刚'
  } else if (diff < 3600000) {
    return `${Math.floor(diff / 60000)}分钟前`
  } else if (diff < 86400000) {
    return `${Math.floor(diff / 3600000)}小时前`
  } else if (diff < 604800000) {
    return `${Math.floor(diff / 86400000)}天前`
  } else {
    return date.toLocaleDateString()
  }
}

const markAsRead = async (notificationId) => {
  try {
    await api.put(`/notifications/${notificationId}/read`, {}, {
      headers: {
        Authorization: `Bearer ${authStore.token}`
      }
    })
    const notification = notifications.value.find(n => n.id === notificationId)
    if (notification) {
      notification.is_read = true
      unreadCount.value--
    }
    notificationService.success('已标记为已读')
    // 清除通知缓存
    api.clearCache('/notifications')
  } catch (error) {
    console.error('标记已读失败:', error)
    notificationService.error('标记已读失败')
  }
}

const markAllAsRead = async () => {
  try {
    await api.put('/notifications/read-all', {}, {
      headers: {
        Authorization: `Bearer ${authStore.token}`
      }
    })
    notifications.value.forEach(notification => {
      notification.is_read = true
    })
    unreadCount.value = 0
    notificationService.success('已标记全部为已读')
    // 清除通知缓存
    api.clearCache('/notifications')
  } catch (error) {
    console.error('标记全部已读失败:', error)
    notificationService.error('标记全部已读失败')
  }
}

const deleteNotification = async (notificationId) => {
  if (!confirm('确定要删除这条通知吗？')) return
  
  try {
    await api.delete(`/notifications/${notificationId}`, {
      headers: {
        Authorization: `Bearer ${authStore.token}`
      }
    })
    const index = notifications.value.findIndex(n => n.id === notificationId)
    if (index !== -1) {
      const notification = notifications.value[index]
      if (!notification.is_read) {
        unreadCount.value--
      }
      notifications.value.splice(index, 1)
      total.value--
    }
    notificationService.success('已删除通知')
    // 清除通知缓存
    api.clearCache('/notifications')
  } catch (error) {
    console.error('删除通知失败:', error)
    notificationService.error('删除通知失败')
  }
}

const viewNotification = async (notification) => {
  if (!notification.is_read) {
    await markAsRead(notification.id)
  }
  
  // 根据通知类型和关联信息跳转到相应页面
  if (notification.related_type === 'post' && notification.related_id) {
    router.push(`/forum/post/${notification.related_id}`)
  } else if (notification.related_type === 'comment' && notification.related_id) {
    // 对于评论，也跳转到帖子页面
    router.push(`/forum/post/${notification.related_id}`)
  }
}

const handlePageChange = (newPage) => {
  page.value = newPage
  getNotifications()
}

const refreshNotifications = () => {
  getNotifications()
}

onMounted(() => {
  getNotifications()
})
</script>

<style scoped>
.notifications-page {
  padding: 20px;
}

.q-item {
  transition: all 0.3s ease;
}

.q-item:hover {
  background-color: #f5f5f5 !important;
}
</style>
