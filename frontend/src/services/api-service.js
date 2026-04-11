import axios from 'axios'
import cacheService from './cache-service'

const API_BASE_URL = 'http://127.0.0.1:8000'

const api = axios.create({
  baseURL: API_BASE_URL
})

// 请求拦截器，添加token
api.interceptors.request.use(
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

// 带缓存的GET请求
api.getWithCache = async (url, config = {}) => {
  const cacheKey = cacheService.generateKey(url, config.params)
  const cachedData = cacheService.get(cacheKey)
  
  if (cachedData) {
    console.log('从缓存获取数据:', cacheKey)
    return { data: cachedData }
  }

  const response = await api.get(url, config)
  cacheService.set(cacheKey, response.data)
  return response
}

// 清除缓存
api.clearCache = (url, params = {}) => {
  const cacheKey = cacheService.generateKey(url, params)
  cacheService.delete(cacheKey)
}

// 清除所有缓存
api.clearAllCache = () => {
  cacheService.clear()
}

export default api