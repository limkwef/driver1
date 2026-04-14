<template>
  <q-page class="favorites-page">
    <div class="page-header">
      <div class="text-h4">收藏夹</div>
      <div class="text-subtitle2 text-grey">收藏重点题目，随时复习</div>
    </div>

    <div class="stats-section">
      <q-card class="stats-card">
        <q-card-section>
          <div class="stats-grid">
            <div class="stat-item">
              <div class="stat-value">{{ stats.total_count }}</div>
              <div class="stat-label">收藏总数</div>
            </div>
            <div class="stat-item">
              <div class="stat-value">{{ subjectStats.length }}</div>
              <div class="stat-label">涉及科目</div>
            </div>
            <div class="stat-item">
              <div class="stat-value">{{ typeStats.length }}</div>
              <div class="stat-label">题型种类</div>
            </div>
          </div>
        </q-card-section>
      </q-card>

      <q-card v-if="subjectStats.length > 0" class="stats-card">
        <q-card-section>
          <div class="text-h6">科目分布</div>
          <div class="distribution-list">
            <div v-for="stat in subjectStats" :key="stat.subject" class="distribution-item">
              <span class="distribution-label">{{ getSubjectLabel(stat.subject) }}</span>
              <q-linear-progress
                :value="stat.count / stats.total_count"
                color="primary"
                class="distribution-progress"
              />
              <span class="distribution-count">{{ stat.count }}题</span>
            </div>
          </div>
        </q-card-section>
      </q-card>

      <q-card v-if="typeStats.length > 0" class="stats-card">
        <q-card-section>
          <div class="text-h6">题型分布</div>
          <div class="distribution-list">
            <div v-for="stat in typeStats" :key="stat.type" class="distribution-item">
              <span class="distribution-label">{{ getQuestionTypeLabel(stat.type) }}</span>
              <q-linear-progress
                :value="stat.count / stats.total_count"
                color="secondary"
                class="distribution-progress"
              />
              <span class="distribution-count">{{ stat.count }}题</span>
            </div>
          </div>
        </q-card-section>
      </q-card>
    </div>

    <div class="action-section">
      <q-btn
        label="开始收藏练习"
        color="primary"
        size="lg"
        class="practice-btn"
        :disable="stats.total_count === 0"
        @click="showPracticeDialog = true"
      />
    </div>

    <q-card class="favorites-list-card">
      <q-card-section>
        <div class="text-h6">收藏列表</div>
      </q-card-section>

      <q-card-section>
        <div v-if="loading" class="text-center q-pa-md">
          <q-spinner color="primary" size="3em" />
          <div class="text-grey q-mt-sm">加载中...</div>
        </div>

        <div v-else-if="favorites.length === 0" class="text-center q-pa-xl">
          <q-icon name="star_border" size="4em" color="grey" />
          <div class="text-h6 text-grey q-mt-md">暂无收藏</div>
          <div class="text-grey">浏览题库时点击收藏按钮添加题目</div>
        </div>

        <q-list v-else separator>
          <q-item
            v-for="item in favorites"
            :key="item.id"
            clickable
            @click="viewDetail(item)"
          >
            <q-item-section>
              <q-item-label>
                <q-badge
                  :color="getQuestionTypeColor(item.question.question_type)"
                  class="q-mr-sm"
                >
                  {{ getQuestionTypeLabel(item.question.question_type) }}
                </q-badge>
                <span class="question-content">{{ item.question.content }}</span>
              </q-item-label>
              <q-item-label caption>
                <span v-if="item.note" class="text-primary">{{ item.note }}</span>
                <span v-if="item.note" class="q-mx-sm">|</span>
                <span class="text-grey">{{ formatDate(item.create_time) }}</span>
              </q-item-label>
            </q-item-section>

            <q-item-section side>
              <q-btn
                flat
                round
                color="negative"
                icon="delete"
                @click.stop="removeFavorite(item)"
              >
                <q-tooltip>取消收藏</q-tooltip>
              </q-btn>
            </q-item-section>
          </q-item>
        </q-list>

        <div v-if="total > pageSize" class="pagination-section q-mt-md">
          <q-pagination
            v-model="page"
            :max="Math.ceil(total / pageSize)"
            :max-pages="6"
            boundary-numbers
            direction-links
            @update:model-value="loadFavorites"
          />
        </div>
      </q-card-section>
    </q-card>

    <q-dialog v-model="showPracticeDialog" no-focus>
      <q-card style="min-width: 350px">
        <q-card-section>
          <div class="text-h6">收藏练习设置</div>
        </q-card-section>

        <q-card-section>
          <q-select
            v-model="practiceConfig.subject"
            label="选择科目"
            :options="subjectOptions"
            class="q-mb-md"
          />
          <q-select
            v-model="practiceConfig.questionCount"
            label="题目数量"
            :options="countOptions"
            class="q-mb-md"
          />
          <q-input
            v-if="practiceConfig.questionCount?.value === 'custom'"
            v-model.number="customQuestionCount"
            label="自定义数量"
            type="number"
            :min="1"
            :max="stats.total_count"
            :hint="`请输入 1-${stats.total_count} 之间的数字`"
          />
        </q-card-section>

        <q-card-actions align="right">
          <q-btn flat label="取消" color="grey" v-close-popup />
          <q-btn
            label="开始练习"
            color="primary"
            :loading="practiceLoading"
            @click="startFavoritePractice"
          />
        </q-card-actions>
      </q-card>
    </q-dialog>

    <q-dialog v-model="showDetailDialog" maximized no-focus>
      <q-card>
        <q-card-section class="row items-center bg-primary text-white">
          <div class="text-h6">收藏详情</div>
          <q-space />
          <q-btn icon="close" flat round dense v-close-popup />
        </q-card-section>

        <q-card-section v-if="selectedItem" class="q-pa-md">
          <!-- 题目信息 -->
          <div class="question-header">
            <div class="question-type-tag" :class="getQuestionTypeClass(selectedItem.question.question_type)">
              {{ getQuestionTypeLabel(selectedItem.question.question_type) }}
            </div>
            <div class="question-subject">
              {{ getSubjectLabel(selectedItem.question.subject) }}
            </div>
            <div class="favorite-time-badge">
              <q-icon name="star" size="xs" />
              收藏于 {{ formatDate(selectedItem.create_time) }}
            </div>
          </div>

          <!-- 题目内容 -->
          <div class="question-content-box">
            {{ selectedItem.question.content }}
          </div>

          <!-- 选项 -->
          <div class="options-section">
            <div
              v-for="(option, key) in selectedItem.question.options"
              :key="key"
              class="option-item"
              :class="{ 'correct-option': key === selectedItem.question.correct_answer }"
            >
              <span class="option-label">{{ key }}</span>
              <span class="option-content">{{ option }}</span>
            </div>
          </div>

          <!-- 正确答案 -->
          <div class="answer-section">
            <div class="answer-label">正确答案</div>
            <div class="answer-value">{{ formatAnswer(selectedItem.question.correct_answer) }}</div>
          </div>

          <!-- 答案解析 -->
          <div class="explanation-section">
            <div class="explanation-label">答案解析</div>
            <div class="explanation-content">{{ selectedItem.question.explanation || '暂无解析' }}</div>
          </div>

          <!-- 收藏备注 -->
          <div v-if="selectedItem.note" class="note-section">
            <div class="note-label">收藏备注</div>
            <div class="note-content">{{ selectedItem.note }}</div>
          </div>
        </q-card-section>

        <q-card-actions align="right" class="q-pa-md">
          <q-btn flat label="关闭" color="grey" v-close-popup />
          <q-btn
            label="取消收藏"
            color="negative"
            icon="delete"
            @click="removeFavorite(selectedItem); showDetailDialog = false"
          />
        </q-card-actions>
      </q-card>
    </q-dialog>
  </q-page>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
import { useQuasar } from 'quasar'

const $q = useQuasar()
const router = useRouter()

const loading = ref(false)
const favorites = ref([])
const stats = ref({
  total_count: 0,
  subject_stats: [],
  type_stats: []
})
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)

const showPracticeDialog = ref(false)
const showDetailDialog = ref(false)
const selectedItem = ref(null)
const practiceLoading = ref(false)

const practiceConfig = ref({
  subject: { label: '全部科目', value: null },
  questionCount: null
})

// 自定义题目数量
const customQuestionCount = ref(1)

const subjectOptions = [
  { label: '全部科目', value: null },
  { label: '科目一', value: 'subject1' },
  { label: '科目四', value: 'subject4' }
]

const countOptions = computed(() => {
  const total = stats.value.total_count || 0
  return [
    { label: `全部 (${total}题)`, value: total },
    { label: '自定义', value: 'custom' }
  ]
})

const subjectStats = computed(() => stats.value.subject_stats || [])
const typeStats = computed(() => stats.value.type_stats || [])

const loadFavorites = async () => {
  loading.value = true
  try {
    const response = await axios.get('/practice/favorites', {
      params: {
        page: page.value,
        page_size: pageSize.value
      }
    })
    favorites.value = response.data.items
    total.value = response.data.total
  } catch (error) {
    console.error('获取收藏列表失败:', error)
    $q.notify({
      type: 'negative',
      message: '获取收藏列表失败'
    })
  } finally {
    loading.value = false
  }
}

const loadStats = async () => {
  try {
    const response = await axios.get('/practice/favorites/stats')
    stats.value = response.data
  } catch (error) {
    console.error('获取收藏统计失败:', error)
  }
}

const viewDetail = (item) => {
  selectedItem.value = item
  showDetailDialog.value = true
}

const removeFavorite = async (item) => {
  try {
    await axios.delete(`/practice/favorites/${item.question.id}`)
    $q.notify({
      type: 'positive',
      message: '已取消收藏'
    })
    loadFavorites()
    loadStats()
  } catch (error) {
    console.error('取消收藏失败:', error)
    $q.notify({
      type: 'negative',
      message: '取消收藏失败'
    })
  }
}

const startFavoritePractice = async () => {
  practiceLoading.value = true
  try {
    let questionCount = practiceConfig.value.questionCount?.value
    
    // 处理自定义数量
    if (questionCount === 'custom') {
      questionCount = customQuestionCount.value
      // 验证数量范围
      const total = stats.value.total_count
      if (questionCount < 1 || questionCount > total) {
        $q.notify({
          type: 'negative',
          message: `请输入 1-${total} 之间的数字`
        })
        practiceLoading.value = false
        return
      }
    }

    const response = await axios.post('/practice/favorite-practice', {
      subject: practiceConfig.value.subject?.value || null,
      question_count: questionCount
    })

    showPracticeDialog.value = false

    // 将题目数据传递给练习页面
    router.push({
      path: '/practice',
      query: {
        session_id: response.data.session_id,
        questions: JSON.stringify(response.data.questions)
      }
    })
  } catch (error) {
    console.error('开始收藏练习失败:', error)
    $q.notify({
      type: 'negative',
      message: error.response?.data?.detail || '开始收藏练习失败'
    })
  } finally {
    practiceLoading.value = false
  }
}

const getSubjectLabel = (subject) => {
  const map = { subject1: '科目一', subject4: '科目四' }
  return map[subject] || subject
}

const getQuestionTypeLabel = (type) => {
  const map = {
    single_choice: '单选题',
    multiple_choice: '多选题',
    judgment: '判断题'
  }
  return map[type] || type
}

const getQuestionTypeColor = (type) => {
  const map = {
    single_choice: 'primary',
    multiple_choice: 'positive',
    judgment: 'warning'
  }
  return map[type] || 'grey'
}

const getQuestionTypeClass = (type) => {
  const map = {
    single_choice: 'type-single',
    multiple_choice: 'type-multiple',
    judgment: 'type-judgment'
  }
  return map[type] || ''
}

const formatAnswer = (answer) => {
  if (!answer) return ''
  if (answer === 'true') return '正确'
  if (answer === 'false') return '错误'
  if (answer.includes(',')) {
    return answer.split(',').join('、')
  }
  return answer
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN')
}

onMounted(() => {
  loadFavorites()
  loadStats()
})
</script>

<style scoped>
.favorites-page {
  padding: 20px;
  max-width: 1000px;
  margin: 0 auto;
}

.page-header {
  text-align: center;
  margin-bottom: 30px;
}

.stats-section {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.stats-card {
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  text-align: center;
}

.stat-item {
  padding: 10px;
}

.stat-value {
  font-size: 2em;
  font-weight: bold;
  color: var(--q-primary);
}

.stat-label {
  color: #666;
  margin-top: 5px;
}

.distribution-list {
  margin-top: 15px;
}

.distribution-item {
  display: flex;
  align-items: center;
  margin-bottom: 10px;
}

.distribution-label {
  width: 80px;
  font-size: 14px;
}

.distribution-progress {
  flex: 1;
  margin: 0 10px;
}

.distribution-count {
  width: 50px;
  text-align: right;
  font-size: 14px;
  color: #666;
}

.action-section {
  text-align: center;
  margin-bottom: 30px;
}

.practice-btn {
  min-width: 200px;
}

.favorites-list-card {
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.question-content {
  line-clamp: 2;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.pagination-section {
  display: flex;
  justify-content: center;
}

.detail-content {
  padding: 20px;
}

.question-type-badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 15px;
  font-size: 14px;
  font-weight: 500;
  color: white;
}

.type-single {
  background-color: #2196f3;
}

.type-multiple {
  background-color: #4caf50;
}

.type-judgment {
  background-color: #ff9800;
}

.question-text {
  font-size: 16px;
  line-height: 1.6;
  padding: 15px;
  background-color: #f9f9f9;
  border-radius: 8px;
}

.options-section {
  margin-top: 15px;
}

.option-item {
  padding: 10px;
  margin-bottom: 8px;
  background-color: #f5f5f5;
  border-radius: 6px;
}

.correct-option {
  background-color: #e8f5e8;
  border-left: 4px solid #4caf50;
}

.answer-section {
  padding: 15px;
  background-color: var(--bg-secondary);
  border-radius: 8px;
}

.correct-answer {
  font-size: 16px;
  color: #4caf50;
}

.explanation-section {
  padding: 15px;
  background-color: #f3e5f5;
  border-radius: 8px;
}

.explanation-text {
  margin-top: 10px;
  line-height: 1.6;
}

.note-section {
  padding: 15px;
  background-color: #e3f2fd;
  border-radius: 8px;
  margin-bottom: 20px;
}

.note-label {
  font-weight: 600;
  margin-bottom: 5px;
  color: #1976d2;
}

.note-content {
  line-height: 1.6;
  color: #333;
}

/* 详情对话框样式 - 与题库页面保持一致 */
.question-header {
  display: flex;
  gap: 15px;
  align-items: center;
  margin-bottom: 20px;
}

.question-type-tag {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 15px;
  font-size: 14px;
  font-weight: 500;
  color: white;
}

.question-subject {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 12px;
  background-color: #e3f2fd;
  color: #1976d2;
}

.favorite-time-badge {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 12px;
  background-color: var(--bg-secondary);
  color: #ff8f00;
}

.question-content-box {
  font-size: 16px;
  line-height: 1.6;
  padding: 15px;
  background-color: #f9f9f9;
  border-radius: 8px;
  margin-bottom: 20px;
}

.options-section {
  margin-bottom: 20px;
}

.option-item {
  display: flex;
  align-items: flex-start;
  padding: 12px 15px;
  margin-bottom: 10px;
  background-color: #f5f5f5;
  border-radius: 6px;
  transition: background-color 0.2s;
}

.option-item:hover {
  background-color: #e8e8e8;
}

.correct-option {
  background-color: #e8f5e8;
  border-left: 4px solid #4caf50;
}

.option-label {
  display: inline-block;
  width: 24px;
  height: 24px;
  line-height: 24px;
  text-align: center;
  background-color: #ddd;
  border-radius: 50%;
  margin-right: 15px;
  font-weight: 500;
  flex-shrink: 0;
}

.option-content {
  flex: 1;
  line-height: 1.4;
}

.answer-section {
  margin-bottom: 20px;
  padding: 15px;
  background-color: #e8f5e8;
  border-radius: 8px;
}

.answer-label {
  font-weight: 600;
  margin-bottom: 5px;
  color: #4caf50;
}

.answer-value {
  font-size: 18px;
  font-weight: 500;
}

.explanation-section {
  margin-bottom: 20px;
  padding: 15px;
  background-color: #f3e5f5;
  border-radius: 8px;
}

.explanation-label {
  font-weight: 600;
  margin-bottom: 5px;
  color: #9c27b0;
}

.explanation-content {
  line-height: 1.6;
  color: #333;
}

@media (max-width: 768px) {
  .stats-grid {
    grid-template-columns: 1fr;
  }

  .question-header {
    flex-wrap: wrap;
  }
}
</style>
