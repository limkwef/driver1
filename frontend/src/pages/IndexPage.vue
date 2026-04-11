<template>
  <q-page class="index-page">
    <!-- 欢迎区域 -->
    <div class="welcome-section">
      <div class="welcome-content">
        <h1 class="text-center text-2xl font-bold q-mb-sm">欢迎回来！</h1>
        <p class="text-center text-gray-600">继续你的驾考学习之旅</p>
      </div>
    </div>

    <!-- 学习统计 -->
    <div class="stats-section q-mx-md q-mt-md">
      <q-card bordered elevated>
        <q-card-section>
          <div class="text-lg font-semibold q-mb-sm">学习统计</div>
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
              <div class="stat-value">{{ item.value }}</div>
              <div class="stat-label">{{ item.label }}</div>
            </div>
          </div>
        </q-card-section>
      </q-card>
    </div>



    <!-- 学习建议 -->
    <div class="recommendations q-mx-md q-mt-md">
      <q-card bordered elevated>
        <q-card-section>
          <div class="text-lg font-semibold q-mb-sm">学习建议</div>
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
            <div class="recommendation-item" v-for="(item, index) in recommendations" :key="index">
              <q-icon :name="item.icon" :class="['recommendation-icon', item.iconClass]" />
              <div class="recommendation-content">
                <div class="recommendation-title">{{ item.title }}</div>
                <div class="recommendation-desc">{{ item.description }}</div>
                <q-btn v-if="item.action" :label="item.action.label" :to="item.action.to" size="sm" :color="item.action.color" class="q-mt-sm" />
              </div>
            </div>
          </div>
        </q-card-section>
      </q-card>
    </div>

    <!-- 最近练习 -->
    <div class="recent-practice q-mx-md q-mt-md q-mb-xl">
      <q-card bordered elevated>
        <q-card-section>
          <div class="flex justify-between items-center q-mb-sm">
            <div class="text-lg font-semibold">最近练习</div>
            <q-btn flat label="查看全部" to="/practice-history" size="sm" />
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
            <div class="recent-item" v-for="(item, index) in recentPractice" :key="index">
              <div class="recent-info">
                <div class="recent-title">{{ item.title }}</div>
                <div class="recent-desc">{{ item.date }} · {{ item.questions }}题</div>
              </div>
              <div class="recent-score">{{ item.score }}分</div>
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
</script>

<style scoped>
.index-page {
  background-color: #f5f5f5;
  min-height: 100vh;
  background-image: linear-gradient(135deg, rgba(25, 118, 210, 0.05) 0%, rgba(33, 150, 243, 0.05) 100%);
}

/* 欢迎区域 */
.welcome-section {
  background: linear-gradient(135deg, #1976d2, #2196f3);
  color: white;
  padding: 3rem 0;
  text-align: center;
  position: relative;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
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
}

.welcome-content {
  max-width: 600px;
  margin: 0 auto;
  position: relative;
  z-index: 1;
  animation: fadeInDown 0.8s ease;
}

/* 卡片样式 */
.stats-section,
.recommendations,
.recent-practice {
  max-width: 800px;
  margin-left: auto;
  margin-right: auto;
}

.q-card {
  transition: all 0.3s ease;
  border-radius: 12px;
  overflow: hidden;
}

.q-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.1) !important;
}

/* 统计数据 */
.stat-item {
  background-color: white;
  padding: 1.5rem;
  border-radius: 10px;
  text-align: center;
  transition: all 0.3s ease;
  border: 1px solid #e3f2fd;
}

.stat-item:hover {
  transform: scale(1.02);
  box-shadow: 0 4px 12px rgba(25, 118, 210, 0.15);
}

.stat-value {
  font-size: 1.75rem;
  font-weight: bold;
  color: #1976d2;
  animation: countUp 1.5s ease-out;
}

.stat-label {
  font-size: 0.875rem;
  color: #6c757d;
  margin-top: 0.25rem;
}

/* 学习建议 */
.recommendation-item {
  display: flex;
  align-items: flex-start;
  margin-bottom: 1.5rem;
  padding-bottom: 1.5rem;
  border-bottom: 1px solid #e9ecef;
  transition: all 0.3s ease;
}

.recommendation-item:hover {
  transform: translateX(5px);
}

.recommendation-item:last-child {
  border-bottom: none;
  margin-bottom: 0;
  padding-bottom: 0;
}

.recommendation-icon {
  font-size: 1.75rem;
  margin-right: 1.25rem;
  margin-top: 0.25rem;
  transition: all 0.3s ease;
}

.recommendation-item:hover .recommendation-icon {
  transform: scale(1.1);
}

.recommendation-title {
  font-weight: bold;
  margin-bottom: 0.25rem;
  font-size: 1.1rem;
}

.recommendation-desc {
  font-size: 0.9rem;
  color: #6c757d;
  margin-bottom: 0.75rem;
  line-height: 1.4;
}

/* 最近练习 */
.recent-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.25rem;
  padding-bottom: 1.25rem;
  border-bottom: 1px solid #e9ecef;
  transition: all 0.3s ease;
}

.recent-item:hover {
  transform: translateX(5px);
  background-color: rgba(25, 118, 210, 0.02);
  border-radius: 8px;
  padding: 0.75rem 1rem 1.25rem;
}

.recent-item:last-child {
  border-bottom: none;
  margin-bottom: 0;
  padding-bottom: 0;
}

.recent-title {
  font-weight: bold;
  margin-bottom: 0.25rem;
  font-size: 1rem;
}

.recent-desc {
  font-size: 0.875rem;
  color: #6c757d;
}

.recent-score {
  font-weight: bold;
  color: #4caf50;
  font-size: 1.1rem;
  padding: 0.5rem 1rem;
  background-color: rgba(76, 175, 80, 0.1);
  border-radius: 20px;
  transition: all 0.3s ease;
}

.recent-item:hover .recent-score {
  background-color: rgba(76, 175, 80, 0.2);
  transform: scale(1.05);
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

/* 卡片入场动画 */
.q-card {
  animation: fadeInUp 0.6s ease;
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

/* 响应式调整 */
@media (max-width: 768px) {
  .welcome-section {
    padding: 2rem 0;
  }
  
  h1.text-2xl {
    font-size: 1.75rem;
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
    margin-bottom: 1rem;
    padding-bottom: 1rem;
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
