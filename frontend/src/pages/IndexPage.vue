<template>
  <q-page class="index-page">
    <!-- 欢迎区域 -->
    <div class="welcome-section">
      <div class="welcome-content">
        <h1 class="text-center text-3xl font-bold q-mb-sm">欢迎回来！</h1>
        <p class="text-center text-gray-100">继续你的驾考学习之旅</p>
        <div class="welcome-stats q-mt-lg">
          <div class="welcome-stat-item" v-for="(item, index) in statItems.slice(0, 2)" :key="index">
            <div class="welcome-stat-value">{{ item.value }}</div>
            <div class="welcome-stat-label">{{ item.label }}</div>
          </div>
        </div>
      </div>
      <!-- 装饰元素 -->
      <div class="welcome-decoration">
        <div class="decoration-circle circle-1"></div>
        <div class="decoration-circle circle-2"></div>
        <div class="decoration-circle circle-3"></div>
      </div>
    </div>

    <!-- 学习统计 -->
    <div class="stats-section q-mx-md q-mt-md">
      <q-card class="stats-card">
        <q-card-section>
          <div class="text-xl font-semibold q-mb-md">学习统计</div>
          <div v-if="loading.stats" class="py-8">
            <!-- 骨架屏 -->
            <div class="grid grid-cols-2 gap-4">
              <div class="stat-item skeleton">
                <div class="skeleton h-8 w-24 q-mb-2"></div>
                <div class="skeleton h-4 w-32"></div>
              </div>
              <div class="stat-item skeleton">
                <div class="skeleton h-8 w-24 q-mb-2"></div>
                <div class="skeleton h-4 w-32"></div>
              </div>
              <div class="stat-item skeleton">
                <div class="skeleton h-8 w-24 q-mb-2"></div>
                <div class="skeleton h-4 w-32"></div>
              </div>
              <div class="stat-item skeleton">
                <div class="skeleton h-8 w-24 q-mb-2"></div>
                <div class="skeleton h-4 w-32"></div>
              </div>
            </div>
          </div>
          <div v-else-if="error.stats" class="text-center py-8 text-negative">
            {{ error.stats }}
          </div>
          <div v-else class="grid grid-cols-2 gap-4">
            <div class="stat-item" v-for="(item, index) in statItems" :key="index">
              <div class="stat-icon" :class="getStatIconClass(index)">
                <q-icon :name="getStatIcon(index)" size="lg" />
              </div>
              <div class="stat-value">{{ item.value }}</div>
              <div class="stat-label">{{ item.label }}</div>
            </div>
          </div>
        </q-card-section>
      </q-card>
    </div>

    <!-- 学习建议 -->
    <div class="recommendations q-mx-md q-mt-md">
      <q-card class="recommendations-card">
        <q-card-section>
          <div class="text-xl font-semibold q-mb-md">学习建议</div>
          <div v-if="loading.recommendations" class="py-8">
            <!-- 骨架屏 -->
            <div v-for="i in 3" :key="i" class="recommendation-item">
              <div class="skeleton h-10 w-10 rounded-full q-mr-4"></div>
              <div class="flex-1">
                <div class="skeleton h-5 w-3/4 q-mb-2"></div>
                <div class="skeleton h-4 w-full q-mb-2"></div>
                <div class="skeleton h-4 w-2/3 q-mb-3"></div>
                <div class="skeleton h-8 w-24"></div>
              </div>
            </div>
          </div>
          <div v-else-if="error.recommendations" class="text-center py-8 text-negative">
            {{ error.recommendations }}
          </div>
          <div v-else-if="recommendations.length === 0" class="text-center py-8 text-gray-500">
            暂无学习建议
          </div>
          <div v-else>
            <div class="recommendation-item" v-for="(item, index) in recommendations" :key="index" :style="{ animationDelay: `${index * 0.1}s` }">
              <div class="recommendation-icon-container" :class="item.iconClass">
                <q-icon :name="item.icon" size="lg" />
              </div>
              <div class="recommendation-content">
                <div class="recommendation-title">{{ item.title }}</div>
                <div class="recommendation-desc">{{ item.description }}</div>
                <q-btn v-if="item.action" :label="item.action.label" :to="item.action.to" size="sm" :color="item.action.color" class="q-mt-sm recommendation-btn" />
              </div>
            </div>
          </div>
        </q-card-section>
      </q-card>
    </div>

    <!-- 最近练习 -->
    <div class="recent-practice q-mx-md q-mt-md q-mb-xl">
      <q-card class="recent-practice-card">
        <q-card-section>
          <div class="flex justify-between items-center q-mb-md">
            <div class="text-xl font-semibold">最近练习</div>
            <q-btn flat label="查看全部" to="/practice-history" size="sm" class="view-all-btn" />
          </div>
          <div v-if="loading.recentPractice" class="py-8">
            <!-- 骨架屏 -->
            <div v-for="i in 3" :key="i" class="recent-item">
              <div class="flex-1">
                <div class="skeleton h-5 w-3/4 q-mb-2"></div>
                <div class="skeleton h-4 w-1/2"></div>
              </div>
              <div class="skeleton h-10 w-16 rounded-full"></div>
            </div>
          </div>
          <div v-else-if="error.recentPractice" class="text-center py-8 text-negative">
            {{ error.recentPractice }}
          </div>
          <div v-else-if="recentPractice.length === 0" class="text-center py-8 text-gray-500">
            暂无练习记录
          </div>
          <div v-else>
            <div class="recent-item" v-for="(item, index) in recentPractice" :key="index" :style="{ animationDelay: `${index * 0.1}s` }">
              <div class="recent-info">
                <div class="recent-title">{{ item.title }}</div>
                <div class="recent-desc">{{ item.date }} · {{ item.questions }}题</div>
                <div class="recent-progress" v-if="item.type === 'practice'">
                  <div class="progress-bar">
                    <div class="progress-fill" :style="{ width: item.score + '%' }"></div>
                  </div>
                </div>
              </div>
              <div class="recent-score" :class="getScoreClass(item.score)">{{ item.score }}分</div>
            </div>
          </div>
        </q-card-section>
      </q-card>
    </div>
  </q-page>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import axios from 'axios'

// 数据状态
const stats = ref({
  totalQuestions: 0,
  correctRate: 0,
  examCount: 0,
  wrongCount: 0
})

// 统计项计算
const statItems = computed(() => [
  { value: stats.value.totalQuestions, label: '总练习题数' },
  { value: stats.value.correctRate + '%', label: '正确率' },
  { value: stats.value.examCount, label: '模拟考试' },
  { value: stats.value.wrongCount, label: '错题数量' }
])

const recommendations = ref([])
const recentPractice = ref([])

// 加载状态
const loading = ref({
  stats: false,
  recommendations: false,
  recentPractice: false
})

// 错误状态
const error = ref({
  stats: null,
  recommendations: null,
  recentPractice: null
})

onMounted(() => {
  // 从API获取真实数据
  loadStats()
  loadRecommendations()
  loadRecentPractice()
})

// 加载统计数据
const loadStats = async () => {
  loading.value.stats = true
  error.value.stats = null
  try {
    const response = await axios.get('/practice/stats')
    const practiceStats = response.data
    // 构建统计数据
    stats.value = {
      totalQuestions: practiceStats.total_questions || 0,
      correctRate: practiceStats.overall_correct_rate || 0,
      examCount: practiceStats.exam_count || 0,
      wrongCount: practiceStats.wrong_question_count || 0
    }
  } catch (err) {
    console.error('加载统计数据失败:', err)
    error.value.stats = '加载统计数据失败'
    // 使用默认数据作为 fallback
    stats.value = {
      totalQuestions: 0,
      correctRate: 0,
      examCount: 0,
      wrongCount: 0
    }
  } finally {
    loading.value.stats = false
  }
}

// 加载学习建议
const loadRecommendations = async () => {
  loading.value.recommendations = true
  error.value.recommendations = null
  try {
    // 先获取统计数据
    const statsResponse = await axios.get('/practice/stats')
    const practiceStats = statsResponse.data
    
    // 确保数据存在
    const overallCorrectRate = practiceStats.overall_correct_rate || 0
    const wrongQuestionCount = practiceStats.wrong_question_count || 0
    const examCount = practiceStats.exam_count || 0
    const totalQuestions = practiceStats.total_questions || 0
    
    // 根据统计数据生成学习建议
    const generatedRecommendations = []
    
    // 如果没有练习记录
    if (totalQuestions === 0) {
      generatedRecommendations.push({
        icon: 'trending_up',
        iconClass: 'text-primary',
        title: '开始练习',
        description: '你还没有进行过练习，建议开始你的学习之旅',
        action: {
          label: '开始练习',
          to: '/practice',
          color: 'primary'
        }
      })
    } else {
      // 如果有错题
      if (wrongQuestionCount > 0) {
        generatedRecommendations.push({
          icon: 'error_outline',
          iconClass: 'text-negative',
          title: '复习错题',
          description: `有${wrongQuestionCount}道错题需要复习，点击进入错题本`,
          action: {
            label: '进入错题本',
            to: '/wrong-questions',
            color: 'negative'
          }
        })
      }
      
      // 根据正确率生成建议
      if (overallCorrectRate < 70) {
        generatedRecommendations.push({
          icon: 'trending_down',
          iconClass: 'text-negative',
          title: '加强练习',
          description: `你的正确率为${overallCorrectRate}%，建议加强基础练习`,
          action: {
            label: '开始练习',
            to: '/practice',
            color: 'primary'
          }
        })
      } else if (overallCorrectRate >= 90) {
        // 如果正确率高于90%
        generatedRecommendations.push({
          icon: 'trending_up',
          iconClass: 'text-positive',
          title: '继续保持',
          description: `你的正确率已达到${overallCorrectRate}%，继续保持`,
          action: {
            label: '挑战考试',
            to: '/exam',
            color: 'accent'
          }
        })
      } else {
        // 中等正确率
        generatedRecommendations.push({
          icon: 'trending_up',
          iconClass: 'text-primary',
          title: '继续练习',
          description: `你的正确率为${overallCorrectRate}%，继续提升`,
          action: {
            label: '开始练习',
            to: '/practice',
            color: 'primary'
          }
        })
      }
    }
    
    // 如果没有考试记录
    if (examCount === 0) {
      generatedRecommendations.push({
        icon: 'quiz',
        iconClass: 'text-accent',
        title: '尝试模拟考试',
        description: '你还没有进行过模拟考试，建议尝试一次',
        action: {
          label: '开始考试',
          to: '/exam',
          color: 'accent'
        }
      })
    }
    
    // 添加查看学习报告的建议
    generatedRecommendations.push({
      icon: 'insights',
      iconClass: 'text-accent',
      title: '查看学习报告',
      description: '了解你的学习进度和薄弱环节',
      action: {
        label: '查看报告',
        to: '/learning-report',
        color: 'accent'
      }
    })
    
    recommendations.value = generatedRecommendations
  } catch (err) {
    console.error('加载学习建议失败:', err)
    error.value.recommendations = '加载学习建议失败'
    // 使用默认建议作为 fallback
    recommendations.value = [
      {
        icon: 'trending_up',
        iconClass: 'text-primary',
        title: '开始练习',
        description: '欢迎使用AI驾考系统，开始你的学习之旅',
        action: {
          label: '开始练习',
          to: '/practice',
          color: 'primary'
        }
      }
    ]
  } finally {
    loading.value.recommendations = false
  }
}

// 加载最近练习和考试记录
const loadRecentPractice = async () => {
  loading.value.recentPractice = true
  error.value.recentPractice = null
  try {
    // 并行获取练习和考试历史数据
    const [practiceResponse, examResponse] = await Promise.all([
      axios.get('/practice/history', {
        params: { page: 1, page_size: 3 }
      }),
      axios.get('/practice/exam/history', {
        params: { page: 1, page_size: 3 }
      })
    ])
    
    // 转换练习数据格式
    const practiceHistory = practiceResponse.data.items.map(item => ({
      id: item.id,
      type: 'practice',
      title: `${item.subject === 'subject1' ? '科目一' : '科目四'}${item.question_count}题练习`,
      date: new Date(item.create_time),
      questions: item.question_count,
      score: Math.round(item.correct_rate)
    }))
    
    // 转换考试数据格式
    const examHistory = examResponse.data.items.map(item => ({
      id: item.id,
      type: 'exam',
      title: `${item.exam_type === 'subject1' ? '科目一' : '科目四'}模拟考试`,
      date: new Date(item.start_time),
      questions: item.question_count,
      score: item.user_score
    }))
    
    // 合并并按时间排序（最新的在前）
    const allHistory = [...practiceHistory, ...examHistory]
      .sort((a, b) => b.date - a.date)
      .slice(0, 3) // 只取最近3条
    
    // 格式化显示日期
    const formattedHistory = allHistory.map(item => {
      const now = new Date()
      const diffDays = Math.floor((now - item.date) / (1000 * 60 * 60 * 24))
      
      let dateStr
      if (diffDays === 0) {
        // 今天
        const hours = item.date.getHours().toString().padStart(2, '0')
        const minutes = item.date.getMinutes().toString().padStart(2, '0')
        dateStr = `今天 ${hours}:${minutes}`
      } else if (diffDays === 1) {
        // 昨天
        dateStr = '昨天'
      } else if (diffDays < 7) {
        // 一周内
        const days = ['周日', '周一', '周二', '周三', '周四', '周五', '周六']
        dateStr = days[item.date.getDay()]
      } else {
        // 其他日期
        const month = (item.date.getMonth() + 1).toString().padStart(2, '0')
        const day = item.date.getDate().toString().padStart(2, '0')
        dateStr = `${month}月${day}日`
      }
      
      return {
        ...item,
        date: dateStr
      }
    })
    
    recentPractice.value = formattedHistory
  } catch (err) {
    console.error('加载最近练习和考试记录失败:', err)
    error.value.recentPractice = '加载最近记录失败'
    // 清空数据，显示无练习记录
    recentPractice.value = []
  } finally {
    loading.value.recentPractice = false
  }
}

// 获取统计项图标
const getStatIcon = (index) => {
  const icons = ['assignment', 'check_circle', 'quiz', 'error_outline']
  return icons[index] || 'info'
}

// 获取统计项图标类
const getStatIconClass = (index) => {
  const classes = ['text-primary', 'text-positive', 'text-accent', 'text-negative']
  return classes[index] || 'text-primary'
}

// 根据分数获取样式类
const getScoreClass = (score) => {
  if (score >= 90) return 'score-excellent'
  if (score >= 70) return 'score-good'
  return 'score-average'
}
</script>

<style scoped>
.index-page {
  background-color: #f8f9fa;
  min-height: 100vh;
  background-image: linear-gradient(135deg, rgba(25, 118, 210, 0.05) 0%, rgba(33, 150, 243, 0.05) 100%);
}

/* 欢迎区域 */
.welcome-section {
  background: linear-gradient(135deg, #1976d2, #2196f3, #42a5f5);
  color: white;
  padding: 4rem 0;
  text-align: center;
  position: relative;
  overflow: hidden;
  box-shadow: 0 4px 30px rgba(0, 0, 0, 0.1);
}

.welcome-section::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: url('data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIxMDAlIiBoZWlnaHQ9IjEwMCUiPjxkZWZzPjxwYXR0ZXJuIGlkPSJwYXR0ZXJuIiB4PSIwIiB5PSIwIiB3aWR0aD0iNDAiIGhlaWdodD0iNDAiIHBhdHRlcm5Vbml0cz0idXNlclNwYWNlT25Vc2UiIHBhdHRlcm5UcmFuc2Zvcm09InJvdGF0ZSgzMCkiPjxjaXJjbGUgY3g9IjIwIiBjeT0iMjAiIHI9IjEiIGZpbGw9IiNmZmYiIG9wYWNpdHk9IjAuMiIvPjwvcGF0dGVybj48L2RlZnM+PHJlY3Qgd2lkdGg9IjEwMCUiIGhlaWdodD0iMTAwJSIgZmlsbD0idXJsKCNwYXR0ZXJuKSIvPjwvc3ZnPg==');
  opacity: 0.3;
  animation: float 20s ease-in-out infinite;
}

@keyframes float {
  0%, 100% {
    transform: translateY(0) rotate(0deg);
  }
  50% {
    transform: translateY(-10px) rotate(180deg);
  }
}

.welcome-content {
  max-width: 800px;
  margin: 0 auto;
  position: relative;
  z-index: 1;
  animation: fadeInDown 0.8s ease;
}

.welcome-stats {
  display: flex;
  justify-content: center;
  gap: 3rem;
  margin-top: 2rem;
  flex-wrap: wrap;
}

.welcome-stat-item {
  text-align: center;
  animation: fadeInUp 0.6s ease 0.2s both;
}

.welcome-stat-value {
  font-size: 2rem;
  font-weight: bold;
  margin-bottom: 0.5rem;
  color: rgba(255, 255, 255, 0.95);
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.welcome-stat-label {
  font-size: 0.9rem;
  color: rgba(255, 255, 255, 0.8);
}

/* 装饰元素 */
.welcome-decoration {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  pointer-events: none;
}

.decoration-circle {
  position: absolute;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.1);
  animation: pulse 3s ease-in-out infinite;
}

.circle-1 {
  width: 200px;
  height: 200px;
  top: -50px;
  right: -50px;
  animation-delay: 0s;
}

.circle-2 {
  width: 150px;
  height: 150px;
  bottom: -30px;
  left: 10%;
  animation-delay: 1s;
}

.circle-3 {
  width: 100px;
  height: 100px;
  top: 30%;
  left: -20px;
  animation-delay: 2s;
}

@keyframes pulse {
  0%, 100% {
    transform: scale(1);
    opacity: 0.3;
  }
  50% {
    transform: scale(1.1);
    opacity: 0.6;
  }
}

/* 卡片样式 */
.stats-section,
.recommendations,
.recent-practice {
  max-width: 800px;
  margin-left: auto;
  margin-right: auto;
}

.stats-card,
.recommendations-card,
.recent-practice-card {
  transition: all 0.3s ease;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  background: var(--bg-secondary);
  border: none;
  animation: fadeInUp 0.6s ease;
}

.stats-card:hover,
.recommendations-card:hover,
.recent-practice-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 12px 30px rgba(0, 0, 0, 0.12) !important;
}

/* 统计数据 */
.stat-item {
  background-color: var(--bg-secondary);
  padding: 1.5rem;
  border-radius: 12px;
  text-align: center;
  transition: all 0.3s ease;
  border: 1px solid #e3f2fd;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  position: relative;
  overflow: hidden;
}

.stat-item::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(90deg, #1976d2, #2196f3);
  transform: scaleX(0);
  transform-origin: left;
  transition: transform 0.3s ease;
}

.stat-item:hover {
  transform: translateY(-3px) scale(1.02);
  box-shadow: 0 8px 25px rgba(25, 118, 210, 0.15);
}

.stat-item:hover::before {
  transform: scaleX(1);
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 1rem;
  background: rgba(25, 118, 210, 0.1);
  transition: all 0.3s ease;
}

.stat-item:hover .stat-icon {
  transform: scale(1.1) rotate(5deg);
}

.stat-value {
  font-size: 1.75rem;
  font-weight: bold;
  color: #1976d2;
  animation: countUp 1.5s ease-out;
  margin-bottom: 0.5rem;
}

.stat-label {
  font-size: 0.875rem;
  color: #6c757d;
  font-weight: 500;
}

/* 学习建议 */
.recommendation-item {
  display: flex;
  align-items: flex-start;
  margin-bottom: 1.5rem;
  padding-bottom: 1.5rem;
  border-bottom: 1px solid #e9ecef;
  transition: all 0.3s ease;
  animation: slideInLeft 0.5s ease;
}

.recommendation-item:hover {
  transform: translateX(8px);
  background-color: rgba(25, 118, 210, 0.02);
  border-radius: 12px;
  padding: 1rem;
  margin-left: -1rem;
  margin-right: -1rem;
}

.recommendation-item:last-child {
  border-bottom: none;
  margin-bottom: 0;
  padding-bottom: 0;
}

.recommendation-icon-container {
  width: 56px;
  height: 56px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 1.25rem;
  margin-top: 0.25rem;
  transition: all 0.3s ease;
  background: rgba(25, 118, 210, 0.1);
}

.recommendation-icon-container.text-primary {
  background: rgba(25, 118, 210, 0.1);
  color: #1976d2;
}

.recommendation-icon-container.text-negative {
  background: rgba(244, 67, 54, 0.1);
  color: #f44336;
}

.recommendation-icon-container.text-positive {
  background: rgba(76, 175, 80, 0.1);
  color: #4caf50;
}

.recommendation-icon-container.text-accent {
  background: rgba(255, 152, 0, 0.1);
  color: #ff9800;
}

.recommendation-item:hover .recommendation-icon-container {
  transform: scale(1.1) rotate(10deg);
}

.recommendation-content {
  flex: 1;
}

.recommendation-title {
  font-weight: bold;
  margin-bottom: 0.5rem;
  font-size: 1.1rem;
  color: #343a40;
}

.recommendation-desc {
  font-size: 0.9rem;
  color: #6c757d;
  margin-bottom: 1rem;
  line-height: 1.5;
}

.recommendation-btn {
  transition: all 0.3s ease;
  border-radius: 20px !important;
  padding: 0.25rem 1.5rem !important;
}

.recommendation-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

/* 最近练习 */
.view-all-btn {
  transition: all 0.3s ease;
  color: #1976d2;
}

.view-all-btn:hover {
  transform: translateX(5px);
  color: #1565c0;
}

.recent-item {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 1.5rem;
  padding-bottom: 1.5rem;
  border-bottom: 1px solid #e9ecef;
  transition: all 0.3s ease;
  animation: slideInLeft 0.5s ease;
}

.recent-item:hover {
  transform: translateX(8px);
  background-color: rgba(25, 118, 210, 0.02);
  border-radius: 12px;
  padding: 1rem;
  margin-left: -1rem;
  margin-right: -1rem;
}

.recent-item:last-child {
  border-bottom: none;
  margin-bottom: 0;
  padding-bottom: 0;
}

.recent-info {
  flex: 1;
  margin-right: 1rem;
}

.recent-title {
  font-weight: bold;
  margin-bottom: 0.5rem;
  font-size: 1rem;
  color: #343a40;
}

.recent-desc {
  font-size: 0.875rem;
  color: #6c757d;
  margin-bottom: 0.75rem;
}

.recent-progress {
  margin-top: 0.5rem;
}

.progress-bar {
  height: 6px;
  background-color: #e9ecef;
  border-radius: 3px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #4caf50, #81c784);
  border-radius: 3px;
  transition: width 0.5s ease;
}

.recent-score {
  font-weight: bold;
  font-size: 1.1rem;
  padding: 0.5rem 1rem;
  border-radius: 20px;
  transition: all 0.3s ease;
  min-width: 60px;
  text-align: center;
}

.score-excellent {
  color: #4caf50;
  background-color: rgba(76, 175, 80, 0.1);
}

.score-good {
  color: #ff9800;
  background-color: rgba(255, 152, 0, 0.1);
}

.score-average {
  color: #f44336;
  background-color: rgba(244, 67, 54, 0.1);
}

.recent-item:hover .recent-score {
  transform: scale(1.05);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

/* 动画效果 */
@keyframes fadeInDown {
  from {
    opacity: 0;
    transform: translateY(-30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes slideInLeft {
  from {
    opacity: 0;
    transform: translateX(-20px);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}

@keyframes countUp {
  from {
    opacity: 0;
    transform: scale(0.8);
  }
  to {
    opacity: 1;
    transform: scale(1);
  }
}

/* 响应式调整 */
@media (max-width: 768px) {
  .welcome-section {
    padding: 3rem 0;
  }
  
  h1.text-3xl {
    font-size: 2rem;
  }
  
  .welcome-stats {
    gap: 2rem;
  }
  
  .welcome-stat-value {
    font-size: 1.5rem;
  }
  
  .stat-value {
    font-size: 1.5rem;
  }
  
  .stat-item {
    padding: 1.25rem;
  }
  
  .recommendation-item {
    margin-bottom: 1.25rem;
    padding-bottom: 1.25rem;
  }
  
  .recent-item {
    margin-bottom: 1.25rem;
    padding-bottom: 1.25rem;
  }
}

/* 骨架屏样式 */
.skeleton {
  background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
  background-size: 200% 100%;
  animation: loading 1.5s ease-in-out infinite;
  border-radius: 4px;
}

@keyframes loading {
  0% {
    background-position: 200% 0;
  }
  100% {
    background-position: -200% 0;
  }
}
</style>
