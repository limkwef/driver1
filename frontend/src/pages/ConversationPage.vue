<template>
  <q-page class="conversation-page">
    <q-card class="card-shadow">
      <q-card-section class="header-section">
        <q-btn
          flat
          icon="arrow_back"
          label="返回"
          @click="goBack"
          class="q-mr-md"
        />
        <div class="user-info" v-if="otherUser">
          <q-avatar size="40px" class="q-mr-sm">
            <img v-if="otherUser.avatar" :src="getImageUrl(otherUser.avatar)" alt="头像" />
            <q-icon v-else name="person" size="24px" />
          </q-avatar>
          <div class="text-h6">{{ otherUser.username }}</div>
        </div>
      </q-card-section>

      <q-separator />

      <q-card-section class="messages-section" ref="messagesContainer">
        <div v-if="loading" class="text-center">
          <q-spinner size="40px" color="primary" />
          <div class="q-mt-sm">加载中...</div>
        </div>

        <div v-else-if="messages.length === 0" class="text-center text-grey">
          <q-icon name="chat_bubble_outline" size="64px" color="grey-4" />
          <div class="q-mt-md">暂无消息</div>
          <div class="q-mt-sm">发送第一条消息开始对话</div>
        </div>

        <div v-else class="messages-list">
          <div
            v-for="message in messages"
            :key="message.id"
            :class="['message-item', message.sender_id === currentUserId ? 'sent' : 'received']"
          >
            <!-- 接收消息的头像和名字 -->
            <div v-if="message.sender_id !== currentUserId" class="message-avatar">
              <q-avatar size="36px">
                <img v-if="otherUser?.avatar" :src="getImageUrl(otherUser.avatar)" alt="头像" />
                <q-icon v-else name="person" size="20px" />
              </q-avatar>
            </div>
            
            <div class="message-main">
              <!-- 接收消息的名字 -->
              <div v-if="message.sender_id !== currentUserId" class="message-name">{{ otherUser?.username }}</div>
              
              <div class="message-bubble">
                <div class="message-content">{{ message.content }}</div>
                <div class="message-time">{{ formatTime(message.created_at) }}</div>
              </div>
            </div>
            
            <!-- 发送消息的头像 -->
            <div v-if="message.sender_id === currentUserId" class="message-avatar">
              <q-avatar size="36px">
                <img v-if="authStore.user?.avatar" :src="getImageUrl(authStore.user.avatar)" alt="头像" />
                <q-icon v-else name="person" size="20px" />
              </q-avatar>
            </div>
          </div>
        </div>
      </q-card-section>

      <q-separator />

      <q-card-section class="input-section">
        <q-form @submit="sendMessage" class="message-form">
          <q-input
            v-model="newMessage"
            placeholder="输入消息..."
            outlined
            autogrow
            :max-height="100"
            class="message-input"
          >
            <template #append>
              <q-btn
                flat
                round
                icon="send"
                color="primary"
                type="submit"
                :disable="!newMessage.trim() || sending"
                :loading="sending"
              />
            </template>
          </q-input>
        </q-form>
      </q-card-section>
    </q-card>
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth-store'
import messageService from '../services/message-service'
import axios from 'axios'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const userId = computed(() => parseInt(route.params.userId))
const currentUserId = computed(() => authStore.user?.id)

const otherUser = ref(null)
const messages = ref([])
const loading = ref(false)
const sending = ref(false)
const newMessage = ref('')
const messagesContainer = ref(null)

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
  return date.toLocaleDateString('zh-CN') + ' ' + date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}

const fetchUserInfo = async () => {
  try {
    const response = await axios.get(`/user/users/${userId.value}`)
    otherUser.value = response.data
  } catch (error) {
    console.error('获取用户信息失败:', error)
  }
}

const fetchMessages = async () => {
  loading.value = true
  try {
    messageService.setToken(authStore.token)
    const response = await messageService.getConversationMessages(userId.value)
    messages.value = response.items.reverse()
    await nextTick()
    scrollToBottom()
  } catch (error) {
    console.error('获取消息失败:', error)
  } finally {
    loading.value = false
  }
}

const sendMessage = async () => {
  if (!newMessage.value.trim()) return

  sending.value = true
  try {
    const message = await messageService.sendMessage(userId.value, newMessage.value.trim())
    messages.value.push(message)
    newMessage.value = ''
    await nextTick()
    scrollToBottom()
  } catch (error) {
    console.error('发送消息失败:', error)
  } finally {
    sending.value = false
  }
}

const scrollToBottom = () => {
  if (messagesContainer.value) {
    const container = messagesContainer.value.$el || messagesContainer.value
    container.scrollTop = container.scrollHeight
  }
}

const goBack = () => {
  router.push('/messages')
}

onMounted(async () => {
  await fetchUserInfo()
  await fetchMessages()
})
</script>

<style scoped>
.conversation-page {
  padding: 20px;
  width: 100%;
  max-width: 100%;
  margin: 0 auto;
  min-height: 80vh;
  height: auto;
}

.card-shadow {
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  height: 80vh;
  min-height: 500px;
  display: flex;
  flex-direction: column;
  width: 100%;
}

.header-section {
  display: flex;
  align-items: center;
  padding: 16px;
}

.user-info {
  display: flex;
  align-items: center;
}

.messages-section {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
  min-height: 300px;
}

.messages-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.message-item {
  display: flex;
  margin-bottom: 8px;
  align-items: flex-end;
}

.message-item.sent {
  flex-direction: row-reverse;
}

.message-item.received {
  flex-direction: row;
}

.message-avatar {
  margin: 0 8px;
  flex-shrink: 0;
}

.message-main {
  display: flex;
  flex-direction: column;
  max-width: 70%;
}

.message-name {
  font-size: 12px;
  color: #666;
  margin-bottom: 4px;
  margin-left: 8px;
}

.message-bubble {
  padding: 12px 16px;
  border-radius: 16px;
  position: relative;
  word-wrap: break-word;
}

.message-item.sent .message-bubble {
  background-color: #1976d2;
  color: white;
  border-bottom-right-radius: 4px;
}

.message-item.received .message-bubble {
  background-color: #f5f5f5;
  color: #333;
  border-bottom-left-radius: 4px;
}

.message-content {
  line-height: 1.4;
  margin-bottom: 4px;
}

.message-time {
  font-size: 11px;
  opacity: 0.7;
}

.message-item.sent .message-time {
  text-align: right;
}

.message-item.received .message-time {
  text-align: left;
}

.input-section {
  padding: 16px;
}

.message-form {
  display: flex;
  gap: 8px;
}

.message-input {
  flex: 1;
}
</style>
