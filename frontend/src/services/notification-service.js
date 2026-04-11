import { Notify } from 'quasar'

class NotificationService {
  success(message, options = {}) {
    Notify.create({
      type: 'positive',
      message: message || '操作成功',
      position: 'top',
      timeout: 3000,
      ...options
    })
  }

  error(message, options = {}) {
    Notify.create({
      type: 'negative',
      message: message || '操作失败',
      position: 'top',
      timeout: 4000,
      ...options
    })
  }

  warning(message, options = {}) {
    Notify.create({
      type: 'warning',
      message: message || '警告',
      position: 'top',
      timeout: 3500,
      ...options
    })
  }

  info(message, options = {}) {
    Notify.create({
      type: 'info',
      message: message || '提示',
      position: 'top',
      timeout: 3000,
      ...options
    })
  }

  networkError() {
    this.error('网络连接失败，请检查网络设置')
  }

  serverError() {
    this.error('服务器错误，请稍后重试')
  }

  unauthorized() {
    this.error('登录已过期，请重新登录')
  }

  forbidden() {
    this.error('没有权限执行此操作')
  }

  notFound() {
    this.error('请求的资源不存在')
  }

  validationError(errors) {
    if (Array.isArray(errors)) {
      this.error(errors[0])
    } else if (typeof errors === 'string') {
      this.error(errors)
    } else {
      this.error('数据验证失败，请检查输入')
    }
  }
}

export default new NotificationService()
