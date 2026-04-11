class PollingService {
  constructor() {
    this.pollingTasks = new Map()
    this.isPageVisible = true
    this.initPageVisibilityListener()
  }

  // 初始化页面可见性监听器
  initPageVisibilityListener() {
    document.addEventListener('visibilitychange', () => {
      this.isPageVisible = document.visibilityState === 'visible'
      if (this.isPageVisible) {
        // 页面可见时，重启所有轮询
        this.restartAllPolling()
      } else {
        // 页面不可见时，暂停所有轮询
        this.pauseAllPolling()
      }
    })
  }

  // 添加轮询任务
  addTask(name, callback, interval = 30000) {
    // 先清除已存在的同名任务
    this.removeTask(name)

    const task = {
      callback,
      interval,
      timer: null
    }

    this.pollingTasks.set(name, task)
    this.startTask(name)

    return () => this.removeTask(name)
  }

  // 启动轮询任务
  startTask(name) {
    const task = this.pollingTasks.get(name)
    if (!task) return

    // 立即执行一次
    this.executeTask(name)

    // 设置定时器
    task.timer = setInterval(() => {
      if (this.isPageVisible) {
        this.executeTask(name)
      }
    }, task.interval)
  }

  // 执行轮询任务
  async executeTask(name) {
    const task = this.pollingTasks.get(name)
    if (!task) return

    try {
      await task.callback()
    } catch (error) {
      console.error(`轮询任务 ${name} 执行失败:`, error)
    }
  }

  // 暂停轮询任务
  pauseTask(name) {
    const task = this.pollingTasks.get(name)
    if (task && task.timer) {
      clearInterval(task.timer)
      task.timer = null
    }
  }

  // 重启轮询任务
  restartTask(name) {
    this.pauseTask(name)
    this.startTask(name)
  }

  // 移除轮询任务
  removeTask(name) {
    this.pauseTask(name)
    this.pollingTasks.delete(name)
  }

  // 暂停所有轮询任务
  pauseAllPolling() {
    for (const name of this.pollingTasks.keys()) {
      this.pauseTask(name)
    }
  }

  // 重启所有轮询任务
  restartAllPolling() {
    for (const name of this.pollingTasks.keys()) {
      this.restartTask(name)
    }
  }

  // 清除所有轮询任务
  clearAll() {
    for (const name of this.pollingTasks.keys()) {
      this.removeTask(name)
    }
  }
}

export default new PollingService()