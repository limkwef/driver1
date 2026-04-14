import { defineStore, acceptHMRUpdate } from 'pinia'
import axios from 'axios'

export const usePracticeStore = defineStore('practice', {
  state: () => ({
    // 练习状态
    isPracticing: false,
    loading: false,
    questions: [],
    currentIndex: 0,
    currentAnswer: null,
    showResult: false,
    isCorrect: false,
    sessionId: null,
    correctCount: 0,
    
    // 练习配置
    practiceConfig: {
      subject: null,
      questionCount: { label: '10题', value: 10 }
    },
    customQuestionCount: 10,
    
    // 练习历史
    practiceHistory: [],
    
    // 进度信息
    progress: 0
  }),

  getters: {
    // 当前题目
    currentQuestion: (state) => {
      return state.questions[state.currentIndex] || {}
    },
    
    // 练习进度
    currentProgress: (state) => {
      if (state.questions.length === 0) return 0
      return (state.currentIndex + 1) / state.questions.length
    },
    
    // 是否是最后一题
    isLastQuestion: (state) => {
      return state.currentIndex === state.questions.length - 1
    },
    
    // 是否可以提交答案
    canSubmit: (state) => {
      if (!state.currentAnswer) return false
      if (Array.isArray(state.currentAnswer)) {
        return state.currentAnswer.length > 0
      }
      return true
    },
    
    // 正确率
    correctRate: (state) => {
      if (state.questions.length === 0) return 0
      return (state.correctCount / state.questions.length) * 100
    },
    
    // 练习配置选项
    subjectOptions: () => [
      { label: '全部科目', value: null },
      { label: '科目一', value: 'subject1' },
      { label: '科目四', value: 'subject4' }
    ],
    
    countOptions: () => [
      { label: '5题', value: 5 },
      { label: '10题', value: 10 },
      { label: '20题', value: 20 },
      { label: '50题', value: 50 },
      { label: '自定义', value: 'custom' }
    ]
  },

  actions: {
    /**
     * 开始练习
     */
    async startPractice() {
      this.loading = true
      try {
        let questionCount = this.practiceConfig.questionCount.value
        if (questionCount === 'custom') {
          questionCount = this.customQuestionCount
        }

        const response = await axios.post('/practice/start', {
          subject: this.practiceConfig.subject?.value || null,
          question_count: questionCount
        })

        this.sessionId = response.data.session_id
        this.questions = response.data.questions
        this.currentIndex = 0
        this.showResult = false
        this.isCorrect = false
        this.correctCount = 0
        this.isPracticing = true

        const firstQuestion = this.questions[0]
        if (firstQuestion.question_type === 'multiple_choice') {
          this.currentAnswer = []
        } else {
          this.currentAnswer = null
        }
        
        // 记录练习开始
        this.addToHistory('start', {
          subject: this.practiceConfig.subject,
          questionCount: questionCount
        })
        
        return response.data
      } catch (error) {
        console.error('开始练习失败:', error)
        throw error
      } finally {
        this.loading = false
      }
    },
    
    /**
     * 提交答案
     */
    async submitAnswer() {
      if (!this.currentAnswer) return
      
      this.loading = true
      try {
        // 格式化答案
        let answer = this.currentAnswer
        if (Array.isArray(answer)) {
          answer = answer.sort().join(',')
        }

        const response = await axios.post('/practice/submit', {
          question_id: this.currentQuestion.id,
          user_answer: answer,
          session_id: this.sessionId
        })
        
        const result = response.data
        this.isCorrect = result.is_correct
        if (result.is_correct) {
          this.correctCount++
        }
        this.showResult = true
        
        // 更新当前题目信息
        this.questions[this.currentIndex] = {
          ...this.questions[this.currentIndex],
          correct_answer: result.correct_answer,
          explanation: result.explanation
        }
        
        // 记录答题历史
        this.addToHistory('answer', {
          questionId: this.currentQuestion.id,
          userAnswer: this.currentAnswer,
          correctAnswer: result.correct_answer,
          isCorrect: result.is_correct
        })
        
        return result
      } catch (error) {
        console.error('提交答案失败:', error)
        throw error
      } finally {
        this.loading = false
      }
    },
    
    /**
     * 下一题
     */
    nextQuestion() {
      if (this.currentIndex < this.questions.length - 1) {
        this.currentIndex++
        // 根据题型重置答案
        const nextQuestion = this.questions[this.currentIndex]
        if (nextQuestion.question_type === 'multiple_choice') {
          this.currentAnswer = []
        } else {
          this.currentAnswer = null
        }
        this.showResult = false
        this.isCorrect = false
      }
    },
    
    /**
     * 结束练习
     */
    endPractice() {
      this.isPracticing = false
      this.questions = []
      this.currentIndex = 0
      this.currentAnswer = null
      this.showResult = false
      this.isCorrect = false
      this.sessionId = null
      this.correctCount = 0
      
      // 记录练习结束
      this.addToHistory('end', {
        correctCount: this.correctCount,
        totalCount: this.questions.length
      })
    },
    
    /**
     * 完成练习
     */
    finishPractice() {
      const result = {
        correctCount: this.correctCount,
        totalCount: this.questions.length,
        correctRate: this.correctRate
      }
      
      // 记录练习完成
      this.addToHistory('finish', result)
      
      this.endPractice()
      return result
    },
    
    /**
     * 设置练习配置
     * @param {object} config 配置对象
     */
    setPracticeConfig(config) {
      this.practiceConfig = { ...this.practiceConfig, ...config }
    },
    
    /**
     * 设置自定义题目数量
     * @param {number} count 题目数量
     */
    setCustomQuestionCount(count) {
      this.customQuestionCount = count
    },
    
    /**
     * 获取题目类型文本
     * @param {string} type 题目类型
     */
    getQuestionTypeText(type) {
      const typeMap = {
        'single_choice': '单选题',
        'multiple_choice': '多选题',
        'judgment': '判断题'
      }
      return typeMap[type] || type
    },
    
    /**
     * 获取题目类型样式类
     * @param {string} type 题目类型
     */
    getQuestionTypeClass(type) {
      const classMap = {
        'single_choice': 'type-single',
        'multiple_choice': 'type-multiple',
        'judgment': 'type-judgment'
      }
      return classMap[type] || ''
    },
    
    /**
     * 格式化答案
     * @param {string|boolean} answer 答案
     */
    formatAnswer(answer) {
      if (!answer) return ''
      if (answer === 'true') return '正确'
      if (answer === 'false') return '错误'
      if (answer.includes(',')) {
        return answer.split(',').join('、')
      }
      return answer
    },
    
    /**
     * 添加到练习历史
     * @param {string} action 操作类型
     * @param {object} data 操作数据
     */
    addToHistory(action, data) {
      this.practiceHistory.push({
        action,
        data,
        timestamp: new Date().toISOString()
      })
      
      // 限制历史记录长度
      if (this.practiceHistory.length > 100) {
        this.practiceHistory.shift()
      }
    },
    
    /**
     * 清空练习历史
     */
    clearHistory() {
      this.practiceHistory = []
    },
    
    /**
     * 重置练习状态
     */
    reset() {
      this.isPracticing = false
      this.loading = false
      this.questions = []
      this.currentIndex = 0
      this.currentAnswer = null
      this.showResult = false
      this.isCorrect = false
      this.sessionId = null
      this.correctCount = 0
      this.practiceConfig = {
        subject: null,
        questionCount: { label: '10题', value: 10 }
      }
      this.customQuestionCount = 10
    }
  },

  persist: {
    key: 'practice',
    paths: ['practiceConfig', 'practiceHistory'],
    storage: localStorage
  }
})

if (import.meta.hot) {
  import.meta.hot.accept(acceptHMRUpdate(usePracticeStore, import.meta.hot))
}
