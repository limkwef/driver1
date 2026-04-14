<template>
  <div class="ai-assistant-wrapper">
    <!-- 浮动按钮 (可拖拽) -->
    <q-btn
      v-if="!isOpen"
      fab
      icon="smart_toy"
      color="primary"
      class="ai-assistant-btn"
      :style="{
        left: btnPosition.x + 'px',
        top: btnPosition.y + 'px',
        right: 'auto',
        bottom: 'auto'
      }"
      @click="openChat"
      @mousedown="startBtnDrag"
      @touchstart="startBtnDrag"
      label="AI"
    />

    <!-- 聊天窗口 (可移动) -->
    <div
      v-if="isOpen"
      class="chat-window-container"
      :style="{
        left: position.x + 'px',
        top: position.y + 'px'
      }"
    >
      <!-- 最小化状态 -->
      <q-card
        v-if="isMinimized"
        class="ai-assistant-minimized"
      >
        <q-card-section 
          class="bg-primary text-white row items-center justify-between" 
          style="padding: 8px 16px; cursor: move;"
          @mousedown="startDrag"
          @touchstart="startDrag"
        >
          <div class="row items-center">
            <q-icon name="smart_toy" class="q-mr-sm" />
            <span>AI学习助手</span>
          </div>
          <div class="row items-center">
            <q-btn
              flat
              round
              dense
              icon="remove"
              color="white"
              @click="restoreChat"
              class="q-mr-sm"
              @mousedown.stop
              @touchstart.stop
            />
            <q-btn
              flat
              round
              dense
              icon="close"
              color="white"
              @click="closeChat"
              @mousedown.stop
              @touchstart.stop
            />
          </div>
        </q-card-section>
      </q-card>

      <!-- 正常聊天窗口 -->
      <q-card
        v-else
        class="ai-assistant-card"
      >
        <q-card-section 
          class="bg-primary text-white row items-center justify-between" 
          style="cursor: move;"
          @mousedown="startDrag"
          @touchstart="startDrag"
        >
          <div class="row items-center">
            <q-icon name="smart_toy" class="q-mr-sm" />
            <span class="text-h6">AI学习助手</span>
          </div>
          <div class="row items-center">
            <q-btn
              flat
              round
              dense
              icon="remove"
              color="white"
              @click="minimizeChat"
              class="q-mr-sm"
              @mousedown.stop
              @touchstart.stop
            />
            <q-btn
              flat
              round
              dense
              icon="close"
              color="white"
              @click="closeChat"
              @mousedown.stop
              @touchstart.stop
            />
          </div>
        </q-card-section>

      <q-card-section class="chat-messages">
        <div v-if="messages.length === 0" class="welcome-message">
          <q-icon name="chat_bubble_outline" size="48px" color="primary" />
          <div class="text-caption q-mt-2">你好！我是AI学习助手</div>
          <div class="text-caption text-grey">可以帮你解答驾考相关问题</div>
        </div>

        <div v-else class="messages-container">
          <div
            v-for="(message, index) in messages"
            :key="index"
            :class="['message', message.role === 'user' ? 'user-message' : 'assistant-message']"
          >
            <div class="message-content">
              <q-icon
                :name="message.role === 'user' ? 'person' : 'smart_toy'"
                :color="message.role === 'user' ? 'primary' : 'amber'"
                class="q-mr-2"
              />
              <div class="message-text">{{ message.content }}</div>
            </div>
          </div>
        </div>

        <div v-if="loading" class="loading-message">
          <q-spinner size="24px" color="primary" />
          <span class="q-ml-2">AI正在思考...</span>
        </div>
      </q-card-section>

      <q-card-section class="chat-input">
        <div class="input-container">
          <q-input
            v-model="userMessage"
            placeholder="输入您的问题..."
            type="textarea"
            outlined
            dense
            autogrow
            @keyup.enter.exact="sendMessage"
            :disable="loading"
          >
            <template v-slot:append>
              <q-btn
                flat
                round
                dense
                icon="send"
                color="primary"
                @click="sendMessage"
                :disable="loading || !userMessage.trim()"
              />
            </template>
          </q-input>
        </div>
      </q-card-section>
      </q-card>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import axios from 'axios'
import { useAIAssistantStore } from '../stores/ai-assistant-store'

const aiStore = useAIAssistantStore()

const userMessage = ref('')
const loading = ref(false)
// 考虑底部导航栏高度，避免重叠
const footerHeight = 75; // 底部导航栏高度 + 安全边距
const position = ref({ x: window.innerWidth - 420, y: window.innerHeight - 640 - footerHeight })
const btnPosition = ref({ x: window.innerWidth - 100, y: window.innerHeight - 100 - footerHeight })
const isDragging = ref(false)
const isBtnDragging = ref(false)
const startX = ref(0)
const startY = ref(0)
const startPosition = ref({ x: 0, y: 0 })

// 从store获取状态
const isOpen = computed(() => aiStore.isOpen)
const isMinimized = computed(() => aiStore.isMinimized)
const messages = computed(() => aiStore.messages)
const sessionId = computed(() => aiStore.sessionId)

const openChat = () => {
  aiStore.openChat()
}

const closeChat = () => {
  aiStore.closeChat()
}

const minimizeChat = () => {
  aiStore.minimizeChat()
}

const restoreChat = () => {
  aiStore.restoreChat()
}

const startDrag = (event) => {
  if (event.target.closest('.q-btn')) return

  isDragging.value = true

  // 支持鼠标和触摸事件
  const clientX = event.touches ? event.touches[0].clientX : event.clientX
  const clientY = event.touches ? event.touches[0].clientY : event.clientY

  startX.value = clientX
  startY.value = clientY
  startPosition.value = { ...position.value }

  // 添加鼠标和触摸事件监听
  document.addEventListener('mousemove', onDrag)
  document.addEventListener('mouseup', stopDrag)
  document.addEventListener('touchmove', onDrag, { passive: false })
  document.addEventListener('touchend', stopDrag)
}

const startBtnDrag = (event) => {
  isBtnDragging.value = true

  // 支持鼠标和触摸事件
  const clientX = event.touches ? event.touches[0].clientX : event.clientX
  const clientY = event.touches ? event.touches[0].clientY : event.clientY

  startX.value = clientX
  startY.value = clientY
  startPosition.value = { ...btnPosition.value }

  // 添加鼠标和触摸事件监听
  document.addEventListener('mousemove', onBtnDrag)
  document.addEventListener('mouseup', stopBtnDrag)
  document.addEventListener('touchmove', onBtnDrag, { passive: false })
  document.addEventListener('touchend', stopBtnDrag)
}

const onBtnDrag = (event) => {
  if (!isBtnDragging.value) return

  // 阻止默认行为，防止页面滚动
  if (event.preventDefault) {
    event.preventDefault()
  }

  // 支持鼠标和触摸事件
  const clientX = event.touches ? event.touches[0].clientX : event.clientX
  const clientY = event.touches ? event.touches[0].clientY : event.clientY

  const deltaX = clientX - startX.value
  const deltaY = clientY - startY.value

  btnPosition.value = {
    x: startPosition.value.x + deltaX,
    y: startPosition.value.y + deltaY
  }
}

const stopBtnDrag = () => {
  isBtnDragging.value = false
  document.removeEventListener('mousemove', onBtnDrag)
  document.removeEventListener('mouseup', stopBtnDrag)
  document.removeEventListener('touchmove', onBtnDrag)
  document.removeEventListener('touchend', stopBtnDrag)
}

const onDrag = (event) => {
  if (!isDragging.value) return

  // 阻止默认行为，防止页面滚动
  if (event.preventDefault) {
    event.preventDefault()
  }

  // 支持鼠标和触摸事件
  const clientX = event.touches ? event.touches[0].clientX : event.clientX
  const clientY = event.touches ? event.touches[0].clientY : event.clientY

  const deltaX = clientX - startX.value
  const deltaY = clientY - startY.value

  position.value = {
    x: startPosition.value.x + deltaX,
    y: startPosition.value.y + deltaY
  }
}

const stopDrag = () => {
  isDragging.value = false
  document.removeEventListener('mousemove', onDrag)
  document.removeEventListener('mouseup', stopDrag)
  document.removeEventListener('touchmove', onDrag)
  document.removeEventListener('touchend', stopDrag)
}

const sendMessage = async () => {
  if (!userMessage.value.trim() || loading.value) return

  const message = userMessage.value.trim()
  userMessage.value = ''

  // 添加用户消息到store
  aiStore.addMessage('user', message)

  loading.value = true

  try {
    const response = await axios.post('/ai/chat', {
      message: message,
      session_id: sessionId.value
    })

    // 保存会话ID
    aiStore.setSessionId(response.data.session_id)

    // 添加AI回复到store
    aiStore.addMessage('assistant', response.data.response)
  } catch (error) {
    console.error('发送消息失败:', error)
    aiStore.addMessage('assistant', '抱歉，发送消息失败，请稍后重试。')
  } finally {
    loading.value = false
  }
}

const updatePosition = () => {
  // 考虑底部导航栏高度，避免重叠
  const footerHeight = 75; // 底部导航栏高度 + 安全边距
  
  position.value = {
    x: window.innerWidth - 420,
    y: window.innerHeight - 640 - footerHeight
  }
  btnPosition.value = {
    x: window.innerWidth - 100,
    y: window.innerHeight - 100 - footerHeight
  }
}

// 监听窗口大小变化
onMounted(() => {
  window.addEventListener('resize', updatePosition)
})

// 清理事件监听器
onUnmounted(() => {
  document.removeEventListener('mousemove', onDrag)
  document.removeEventListener('mouseup', stopDrag)
  document.removeEventListener('touchmove', onDrag)
  document.removeEventListener('touchend', stopDrag)
  document.removeEventListener('mousemove', onBtnDrag)
  document.removeEventListener('mouseup', stopBtnDrag)
  document.removeEventListener('touchmove', onBtnDrag)
  document.removeEventListener('touchend', stopBtnDrag)
  window.removeEventListener('resize', updatePosition)
})
</script>

<style scoped>
.ai-assistant-wrapper {
  position: relative;
}

/* 浮动按钮 */
.ai-assistant-btn {
  position: fixed;
  z-index: 1000;
  width: 60px;
  height: 60px;
  cursor: move;
  transition: all 0.3s ease;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.ai-assistant-btn:hover {
  transform: scale(1.1);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.2);
}

/* 聊天窗口容器 */
.chat-window-container {
  position: fixed;
  z-index: 1001;
  cursor: default;
  animation: fadeIn 0.3s ease;
}

/* 聊天窗口卡片 */
.ai-assistant-card {
  width: 400px;
  max-height: 600px;
  display: flex;
  flex-direction: column;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
  transition: all 0.3s ease;
}

.ai-assistant-card:hover {
  box-shadow: 0 12px 30px rgba(0, 0, 0, 0.2);
}

/* 最小化状态 */
.ai-assistant-minimized {
  width: 200px;
  cursor: pointer;
  border-radius: 10px;
  overflow: hidden;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  transition: all 0.3s ease;
}

.ai-assistant-minimized:hover {
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.2);
}

/* 聊天消息区域 */
.chat-messages {
  flex: 1;
  overflow-y: auto;
  max-height: 400px;
  padding: 15px;
  background-color: #fafafa;
}

/* 欢迎消息 */
.welcome-message {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #666;
  animation: fadeIn 0.5s ease;
}

/* 消息容器 */
.messages-container {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

/* 消息项 */
.message {
  display: flex;
  justify-content: flex-start;
  animation: fadeIn 0.3s ease;
}

.user-message {
  justify-content: flex-end;
}

/* 消息内容 */
.message-content {
  display: flex;
  align-items: flex-start;
  max-width: 80%;
  padding: 12px 16px;
  border-radius: 18px;
  background-color: #f5f5f5;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
  transition: all 0.2s ease;
}

.message-content:hover {
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
}

.user-message .message-content {
  background-color: #e3f2fd;
  flex-direction: row-reverse;
}

/* 消息文本 */
.message-text {
  word-wrap: break-word;
  white-space: pre-wrap;
  line-height: 1.4;
}

/* 加载消息 */
.loading-message {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 15px;
  color: #666;
  animation: fadeIn 0.3s ease;
}

/* 输入区域 */
.chat-input {
  padding: 15px;
  border-top: 1px solid #e0e0e0;
  background-color: var(--bg-secondary);
}

.input-container {
  display: flex;
  gap: 10px;
}

/* 输入框 */
.q-input {
  transition: all 0.3s ease;
}

.q-input:hover {
  box-shadow: 0 2px 8px rgba(25, 118, 210, 0.1);
}

/* 发送按钮 */
.q-btn {
  transition: all 0.2s ease;
}

.q-btn:hover {
  transform: scale(1.05);
}

/* 动画效果 */
@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* 消息发送动画 */
@keyframes messageSlideIn {
  from {
    opacity: 0;
    transform: translateY(20px) scale(0.9);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

.message {
  animation: messageSlideIn 0.3s ease;
}

/* 头部区域 */
.q-card-section.bg-primary {
  background: linear-gradient(135deg, #1976d2, #2196f3);
  transition: all 0.3s ease;
}

.q-card-section.bg-primary:hover {
  background: linear-gradient(135deg, #1565c0, #1976d2);
}

/* 响应式调整 */
@media (max-width: 768px) {
  .ai-assistant-card {
    width: 300px;
    max-height: 500px;
  }

  .ai-assistant-btn {
    width: 50px;
    height: 50px;
  }

  .ai-assistant-minimized {
    width: 160px;
  }

  .chat-messages {
    padding: 12px;
  }

  .chat-input {
    padding: 12px;
  }

  .message-content {
    padding: 10px 14px;
  }
}
</style>
