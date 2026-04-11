<template>
  <q-btn flat icon="chat" to="/messages" label="私信">
    <q-badge
      v-if="unreadCount > 0"
      color="red"
      floating
      :label="unreadCount > 99 ? '99+' : unreadCount"
    />
  </q-btn>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useAuthStore } from '../stores/auth-store'
import messageService from '../services/message-service'
import pollingService from '../services/polling-service'

const authStore = useAuthStore()
const unreadCount = ref(0)
let removePolling = null

const fetchUnreadCount = async () => {
  if (!authStore.isAuthenticated) return
  
  try {
    messageService.setToken(authStore.token)
    const response = await messageService.getUnreadCount()
    unreadCount.value = response.unread_count
  } catch (error) {
    console.error('获取未读消息数量失败:', error)
  }
}

onMounted(() => {
  fetchUnreadCount()
  // 使用轮询服务，避免重复创建定时器
  removePolling = pollingService.addTask('message-unread-count', fetchUnreadCount, 30000)
})

onUnmounted(() => {
  if (removePolling) {
    removePolling()
  }
})
</script>
