import { ref } from 'vue'

class LoadingService {
  constructor() {
    this.isLoading = ref(false)
    this.loadingCount = 0
    this.loadingMessage = ref('')
  }

  show(message = '加载中...') {
    this.loadingCount++
    this.loadingMessage.value = message
    this.isLoading.value = true
  }

  hide() {
    this.loadingCount--
    if (this.loadingCount <= 0) {
      this.loadingCount = 0
      this.isLoading.value = false
      this.loadingMessage.value = ''
    }
  }

  reset() {
    this.loadingCount = 0
    this.isLoading.value = false
    this.loadingMessage.value = ''
  }

  get loading() {
    return this.isLoading.value
  }

  get message() {
    return this.loadingMessage.value
  }
}

export default new LoadingService()
