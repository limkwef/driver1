<template>
  <q-btn-dropdown flat icon="notifications" label="通知">
    <template #append>
      <q-badge v-if="unreadCount > 0" color="red" floating>
        {{ unreadCount > 99 ? '99+' : unreadCount }}
      </q-badge>
    </template>
    <q-list v-if="notifications.length > 0" style="max-height: 400px; overflow-y: auto;">
      <q-item v-for="notification in notifications" :key="notification.id" clickable v-ripple @click="viewNotification(notification)">
        <q-item-section avatar>
          <q-avatar :color="getNotificationColor(notification.type)" text-color="white">
            <q-icon :name="getNotificationIcon(notification.type)" />
          </q-avatar>
        </q-item-section>
        <q-item-section>
          <q-item-label :class="{ 'font-medium': !notification.is_read }">
            {{ notification.title }}
          </q-item-label>
          <q-item-label caption>{{ formatTime(notification.created_at) }}</q-item-label>
        </q-item-section>
        <q-item-section side>
          <q-icon v-if="!notification.is_read" name="circle" size="8px" color="blue" />
        </q-item-section>
      </q-item>
    </q-list>
    <q-list v-else>
      <q-item>
        <q-item-section>
          <q-item-label class="text-center text-gray-500">暂无通知</q-item-label>
        </q-item-section>
      </q-item>
    </q-list>
    <q-separator v-if="notifications.length > 0" />
    <q-list>
      <q-item clickable v-ripple to="/notifications">
        <q-item-section>
          <q-item-label class="text-center text-primary">查看全部</q-item-label>
        </q-item-section>
      </q-item>
    </q-list>
  </q-btn-dropdown>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth-store'
import api from '../services/api-service'
import pollingService from '../services/polling-service'

const router = useRouter()
const authStore = useAuthStore()
const unreadCount = ref(0)
const notifications = ref([])
let removePolling = null

const getNotifications = async () => {
  if (!authStore.isAuthenticated) return
  
  try {
    const response = await api.getWithCache('/notifications', {
      headers: {
        Authorization: `Bearer ${authStore.token}`
      }
    })
    notifications.value = response.data.items.slice(0, 5) // 只显示最近5条
    unreadCount.value = response.data.unread_count
  } catch (error) {
    console.error('获取通知失败:', error)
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
  } else {
    router.push('/notifications')
  }
}

const markAsRead = async (notificationId) => {
  try {
    await api.put(`/notifications/${notificationId}/read`, {}, {
      headers: {
        Authorization: `Bearer ${authStore.token}`
      }
    })
    // 更新本地通知状态
    const notification = notifications.value.find(n => n.id === notificationId)
    if (notification) {
      notification.is_read = true
      unreadCount.value--
    }
    // 清除通知缓存，确保下次获取最新状态
    api.clearCache('/notifications')
  } catch (error) {
    console.error('标记已读失败:', error)
  }
}

onMounted(() => {
  getNotifications()
  // 使用轮询服务，避免重复创建定时器
  removePolling = pollingService.addTask('notifications', getNotifications, 30000)
})

onUnmounted(() => {
  if (removePolling) {
    removePolling()
  }
})
</script>

<style scoped>
.q-badge {
  position: absolute;
  top: 0;
  right: 0;
}
</style>