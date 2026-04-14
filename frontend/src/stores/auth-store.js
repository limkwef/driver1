import { defineStore } from 'pinia'
import axios from 'axios'
import notificationService from 'src/services/notification-service'
import encryptionService from 'src/services/encryption-service'

// 配置axios基础URL
const API_BASE_URL = 'http://localhost:8000'

axios.defaults.baseURL = API_BASE_URL

// 请求拦截器，添加token
axios.interceptors.request.use(
  config => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 响应拦截器，统一处理错误
  axios.interceptors.response.use(
    response => {
      return response
    },
    error => {
      if (error.response) {
        // 服务器返回错误
        const status = error.response.status
        const data = error.response.data
        
        // 检查是否是登录接口的错误
        const isLoginRequest = error.config.url === '/auth/login' || error.config.url === '/auth/login/encrypted'
        
        // 避免重复处理401错误，且不是登录请求
        if (status === 401 && !error.config._retry && !isLoginRequest) {
          // 标记请求已重试
          error.config._retry = true
          
          // 清除token并跳转到登录页
          notificationService.unauthorized()
          localStorage.removeItem('token')
          
          // 延迟跳转到登录页，避免多次跳转
          setTimeout(() => {
            window.location.href = '/login'
          }, 1000)
        } else if (status !== 401 || isLoginRequest) {
          // 处理其他错误，包括登录请求的401错误
          switch (status) {
            case 400:
              if (data.detail) {
                // 登录请求的错误不显示通知，由登录页面处理
                if (!isLoginRequest) {
                  notificationService.error(data.detail)
                }
              } else {
                notificationService.validationError(data)
              }
              break
            case 401:
              // 登录请求的401错误不显示通知，由登录页面处理
              if (!isLoginRequest) {
                notificationService.unauthorized()
              }
              break
            case 403:
              notificationService.forbidden()
              break
            case 404:
              notificationService.notFound()
              break
            case 500:
            case 502:
            case 503:
            case 504:
              notificationService.serverError()
              break
            default:
              // 登录请求的错误不显示通知，由登录页面处理
              if (!isLoginRequest) {
                notificationService.error(data.detail || data.message || '请求失败，请稍后重试')
              }
          }
        }
      } else if (error.request) {
        // 请求已发出但没有收到响应
        notificationService.networkError()
      } else {
        // 请求配置出错
        notificationService.error('请求配置错误')
      }
      
      return Promise.reject(error)
    }
  )

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: null,
    token: localStorage.getItem('token') || null,
    isAuthenticated: !!localStorage.getItem('token'),
    activeTab: 'home'
  }),

  getters: {
    isAdmin: (state) => {
      return state.user && state.user.role === 'admin'
    }
  },

  actions: {
    async login(credentials) {
      try {
        const response = await axios.post('/auth/login', credentials, {
          headers: {
            'Content-Type': 'application/x-www-form-urlencoded'
          },
          transformRequest: [(data) => {
            let formData = ''
            for (const key in data) {
              formData += `${encodeURIComponent(key)}=${encodeURIComponent(data[key])}&`
            }
            return formData.slice(0, -1)
          }]
        })

        const { access_token } = response.data
        this.token = access_token
        this.isAuthenticated = true
        localStorage.setItem('token', access_token)

        return response.data
      } catch (error) {
        throw new Error(error.message || '登录失败')
      }
    },

    async loginEncrypted(credentials) {
      try {
        // 构建加密登录数据
        const encryptedData = await encryptionService.buildEncryptedLoginData(
          credentials.username,
          credentials.password
        )

        // 发送加密登录请求
        const response = await axios.post('/auth/login/encrypted', encryptedData, {
          headers: {
            'Content-Type': 'application/json'
          }
        })

        const { access_token } = response.data
        this.token = access_token
        this.isAuthenticated = true
        localStorage.setItem('token', access_token)

        return response.data
      } catch (error) {
        console.error('加密登录错误:', error)
        throw new Error(error.response?.data?.detail || error.message || '加密登录失败')
      }
    },

    async register(userData) {
      try {
        const response = await axios.post('/auth/register', userData)
        return response.data
      } catch (error) {
        throw new Error(error.message || '注册失败')
      }
    },

    logout() {
      this.token = null
      this.user = null
      this.isAuthenticated = false
      this.activeTab = 'home'
      localStorage.removeItem('token')
    },

    setActiveTab(tab) {
      this.activeTab = tab
    },

    async fetchUser() {
      try {
        const response = await axios.get('/user/me')
        this.user = response.data
        return response.data
      } catch (error) {
        console.error('获取用户信息失败:', error)
        this.logout()
        throw new Error(error.message || '获取用户信息失败')
      }
    },

    async updateUser(userData) {
      try {
        const response = await axios.put('/user/me', userData)
        this.user = response.data
        return response.data
      } catch (error) {
        const errorMessage = error.response?.data?.detail || error.message || '更新用户信息失败'
        throw new Error(typeof errorMessage === 'string' ? errorMessage : '更新用户信息失败')
      }
    },

    async changePassword(passwordData) {
      try {
        const response = await axios.post('/user/change-password', passwordData)
        return response.data
      } catch (error) {
        let errorMessage = '修改密码失败'
        if (error.response?.data?.detail) {
          // 确保 errorMessage 是字符串
          errorMessage = typeof error.response.data.detail === 'string' ? error.response.data.detail : '旧密码输入错误'
        } else if (error.message) {
          errorMessage = error.message
        }
        if (errorMessage.includes('旧密码') || errorMessage.includes('原密码') || errorMessage.includes('密码错误')) {
          throw new Error('旧密码输入错误，请重新输入')
        }
        throw new Error(errorMessage)
      }
    },

    async uploadAvatar(file) {
      try {
        const formData = new FormData()
        formData.append('file', file)

        const response = await axios.post('/user/upload-avatar', formData, {
          headers: {
            'Content-Type': 'multipart/form-data'
          }
        })

        this.user = response.data
        return response.data
      } catch (error) {
        const errorMessage = error.response?.data?.detail || error.message || '上传头像失败'
        throw new Error(typeof errorMessage === 'string' ? errorMessage : '上传头像失败')
      }
    }
  },

  persist: {
    key: 'auth',
    paths: ['activeTab'],
    storage: localStorage
  }
})
