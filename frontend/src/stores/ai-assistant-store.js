import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useAIAssistantStore = defineStore('aiAssistant', () => {
  // 状态
  const isOpen = ref(false)
  const isMinimized = ref(false)
  const messages = ref([])
  const sessionId = ref(null)

  // 打开聊天窗口
  const openChat = () => {
    isOpen.value = true
    isMinimized.value = false
  }

  // 关闭聊天窗口
  const closeChat = () => {
    isOpen.value = false
    isMinimized.value = false
  }

  // 切换聊天窗口
  const toggleChat = () => {
    if (isOpen.value && !isMinimized.value) {
      // 如果已打开且未最小化，则最小化
      isMinimized.value = true
    } else if (isOpen.value && isMinimized.value) {
      // 如果已打开但最小化，则恢复
      isMinimized.value = false
    } else {
      // 如果关闭，则打开
      isOpen.value = true
      isMinimized.value = false
    }
  }

  // 最小化聊天窗口
  const minimizeChat = () => {
    isMinimized.value = true
  }

  // 恢复聊天窗口
  const restoreChat = () => {
    isMinimized.value = false
  }

  // 添加消息
  const addMessage = (role, content) => {
    messages.value.push({
      role,
      content,
      timestamp: new Date().toISOString()
    })
  }

  // 清空消息
  const clearMessages = () => {
    messages.value = []
    sessionId.value = null
  }

  // 设置会话ID
  const setSessionId = (id) => {
    sessionId.value = id
  }

  return {
    isOpen,
    isMinimized,
    messages,
    sessionId,
    openChat,
    closeChat,
    toggleChat,
    minimizeChat,
    restoreChat,
    addMessage,
    clearMessages,
    setSessionId
  }
})
