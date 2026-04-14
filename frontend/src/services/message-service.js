import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000'

const api = axios.create({
  baseURL: API_BASE_URL
})

class MessageService {
  constructor() {
    this.api = api
  }

  setToken(token) {
    if (token) {
      this.api.defaults.headers.common['Authorization'] = `Bearer ${token}`
    } else {
      delete this.api.defaults.headers.common['Authorization']
    }
  }

  async getConversations() {
    const response = await this.api.get('/messages/conversations')
    return response.data
  }

  async getConversationMessages(userId, page = 1, pageSize = 20) {
    const response = await this.api.get(`/messages/conversation/${userId}`, {
      params: {
        page,
        page_size: pageSize
      }
    })
    return response.data
  }

  async sendMessage(receiverId, content) {
    const response = await this.api.post('/messages', {
      receiver_id: receiverId,
      content
    })
    return response.data
  }

  async markMessageAsRead(messageId) {
    const response = await this.api.put(`/messages/${messageId}/read`)
    return response.data
  }

  async markAllMessagesAsRead(userId) {
    const response = await this.api.put(`/messages/conversation/${userId}/read-all`)
    return response.data
  }

  async getUnreadCount() {
    const response = await this.api.get('/messages/unread/count')
    return response.data
  }
}

export default new MessageService()
