class CacheService {
  constructor() {
    this.cache = new Map()
    this.defaultExpiry = 5 * 60 * 1000 // 默认5分钟过期
  }

  /**
   * 设置缓存
   * @param {string} key 缓存键
   * @param {any} value 缓存值
   * @param {number} expiry 过期时间（毫秒）
   */
  set(key, value, expiry = this.defaultExpiry) {
    const item = {
      value,
      expiry: Date.now() + expiry
    }
    this.cache.set(key, item)
  }

  /**
   * 获取缓存
   * @param {string} key 缓存键
   * @returns {any|null} 缓存值，过期或不存在则返回null
   */
  get(key) {
    const item = this.cache.get(key)
    if (!item) return null

    if (Date.now() > item.expiry) {
      this.cache.delete(key)
      return null
    }

    return item.value
  }

  /**
   * 删除缓存
   * @param {string} key 缓存键
   */
  delete(key) {
    this.cache.delete(key)
  }

  /**
   * 清除所有缓存
   */
  clear() {
    this.cache.clear()
  }

  /**
   * 生成缓存键
   * @param {string} url 请求URL
   * @param {object} params 请求参数
   * @returns {string} 缓存键
   */
  generateKey(url, params = {}) {
    const paramsStr = Object.keys(params)
      .sort()
      .map(key => `${key}=${params[key]}`)
      .join('&')
    return `${url}${paramsStr ? '?' + paramsStr : ''}`
  }
}

export default new CacheService()