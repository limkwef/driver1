<template>
  <q-page class="messages-page">
    <q-card class="card-shadow">
      <q-card-section>
        <div class="text-h4 q-mb-md">私信</div>
      </q-card-section>

      <q-card-section v-if="loading" class="text-center">
        <q-spinner size="40px" color="primary" />
        <div class="q-mt-sm">加载中...</div>
      </q-card-section>

      <q-card-section v-else-if="conversations.length === 0" class="text-center">
        <q-icon name="chat" size="64px" color="grey-4" />
        <div class="text-grey q-mt-md">暂无私信对话</div>
        <div class="text-caption text-grey q-mt-sm">关注其他用户并相互关注后可以发送私信</div>
      </q-card-section>

      <q-list v-else separator>
        <q-item
          v-for="conversation in conversations"
          :key="conversation.user_id"
          clickable
          @click="openConversation(conversation)"
          class="conversation-item"
        >
          <q-item-section avatar>
            <q-avatar size="48px">
              <img v-if="conversation.user_avatar" :src="getImageUrl(conversation.user_avatar)" alt="头像" />
              <q-icon v-else name="person" size="32px" />
            </q-avatar>
          </q-item-section>

          <q-item-section>
            <q-item-label class="text-weight-medium">
              {{ conversation.user_name }}
            </q-item-label>
            <q-item-label caption class="text-grey">
              {{ conversation.last_message }}
            </q-item-label>
          </q-item-section>

          <q-item-section side top>
            <q-item-label caption class="text-grey">
              {{ formatTime(conversation.last_message_time) }}
            </q-item-label>
            <q-badge
              v-if="conversation.unread_count > 0"
              color="red"
              :label="conversation.unread_count > 99 ? '99+' : conversation.unread_count"
              class="q-mt-xs"
            />
          </q-item-section>
        </q-item>
      </q-list>
    </q-card>
  </q-page>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth-store'
import messageService from '../services/message-service'

const router = useRouter()
const authStore = useAuthStore()

const conversations = ref([])
const loading = ref(false)

const API_BASE_URL = 'http://127.0.0.1:8000'

const getImageUrl = (url) => {
  if (!url) return ''
  if (url.startsWith('http://') || url.startsWith('https://')) {
    return url
  }
  return API_BASE_URL + url
}

const formatTime = (time) => {
  if (!time) return ''
  const date = new Date(time)
  const now = new Date()
  const diff = now - date

  if (diff < 60000) {
    return '刚刚'
  }
  if (diff < 3600000) {
    return `${Math.floor(diff / 60000)}分钟前`
  }
  if (diff < 86400000) {
    return `${Math.floor(diff / 3600000)}小时前`
  }
  if (diff < 604800000) {
    return `${Math.floor(diff / 86400000)}天前`
  }
  return date.toLocaleDateString('zh-CN')
}

const fetchConversations = async () => {
  loading.value = true
  try {
    messageService.setToken(authStore.token)
    const response = await messageService.getConversations()
    conversations.value = response.items
  } catch (error) {
    console.error('获取对话列表失败:', error)
  } finally {
    loading.value = false
  }
}

const openConversation = (conversation) => {
  router.push(`/messages/conversation/${conversation.user_id}`)
}

onMounted(() => {
  fetchConversations()
})
</script>

<style scoped>
.messages-page {
  padding: 20px;
  max-width: 800px;
  margin: 0 auto;
  padding-top: 80px;
}

.card-shadow {
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.conversation-item {
  transition: background-color 0.2s;
}

.conversation-item:hover {
  background-color: #f5f5f5;
}
</style>
