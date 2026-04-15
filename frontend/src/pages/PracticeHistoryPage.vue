<template>
  <q-page class="practice-history-page">
    <div class="page-header">
      <div class="text-h4">练习记录</div>
      <div class="text-subtitle2 text-grey">查看学习轨迹，分析薄弱环节</div>
    </div>

    <div class="stats-section">
      <q-card class="stats-card">
        <q-card-section>
          <div class="text-h6">学习统计</div>
          <div class="stats-grid">
            <div class="stat-item">
              <div class="stat-value">{{ stats.total_sessions }}</div>
              <div class="stat-label">练习次数</div>
            </div>
            <div class="stat-item">
              <div class="stat-value">{{ stats.total_questions }}</div>
              <div class="stat-label">答题总数</div>
            </div>
            <div class="stat-item">
              <div class="stat-value">{{ stats.total_correct }}</div>
              <div class="stat-label">答对题数</div>
            </div>
            <div class="stat-item">
              <div class="stat-value">{{ stats.overall_correct_rate || 0 }}%</div>
              <div class="stat-label">平均正确率</div>
            </div>
          </div>
        </q-card-section>
      </q-card>

      <q-card v-if="subjectStats.length > 0" class="stats-card">
        <q-card-section>
          <div class="text-h6">科目统计</div>
          <div class="subject-stats">
            <div v-for="stat in subjectStats" :key="stat.subject" class="subject-stat-item">
              <div class="subject-header">
                <span class="subject-name">{{ getSubjectLabel(stat.subject) }}</span>
                <span class="subject-rate">{{ calculateRate(stat.correct_count, stat.question_count) }}%</span>
              </div>
              <q-linear-progress
                :value="stat.correct_count / stat.question_count"
                color="primary"
                class="subject-progress"
              />
              <div class="subject-detail">
                <span>练习 {{ stat.session_count }} 次</span>
                <span>答题 {{ stat.question_count }} 题</span>
                <span>正确 {{ stat.correct_count }} 题</span>
              </div>
            </div>
          </div>
        </q-card-section>
      </q-card>
    </div>

    <q-card class="history-list-card">
      <q-card-section>
        <div class="flex items-center justify-between">
          <div class="text-h6">练习历史</div>
          <q-btn
            v-if="selectedHistory.length > 0"
            label="批量删除"
            color="negative"
            icon="delete"
            @click="batchDeleteHistory"
          />
        </div>
      </q-card-section>

      <q-card-section>
        <div v-if="loading" class="text-center q-pa-md">
          <q-spinner color="primary" size="3em" />
          <div class="text-grey q-mt-sm">加载中...</div>
        </div>

        <div v-else-if="history.length === 0" class="text-center q-pa-xl">
          <q-icon name="history" size="4em" color="grey" />
          <div class="text-h6 text-grey q-mt-md">暂无练习记录</div>
          <div class="text-grey">开始练习后将在这里显示记录</div>
          <q-btn
            label="开始练习"
            color="primary"
            class="q-mt-md"
            to="/practice"
          />
        </div>

        <q-list v-else separator>
          <q-item
            v-for="item in history"
            :key="item.id"
            class="history-item"
          >
            <q-item-section>
              <q-checkbox v-model="selectedHistory" :val="item.id" />
            </q-item-section>
            <q-item-section avatar>
              <q-avatar
                :color="getRateColor(item.correct_rate)"
                text-color="white"
                size="50px"
              >
                {{ item.correct_rate }}%
              </q-avatar>
            </q-item-section>

            <q-item-section>
              <q-item-label>
                <span v-if="item.subject" class="subject-badge">
                  {{ getSubjectLabel(item.subject) }}
                </span>
                <span class="question-count">共 {{ item.question_count }} 题</span>
              </q-item-label>
              <q-item-label caption>
                <span class="correct-info">
                  正确 {{ item.correct_count }} 题，
                  错误 {{ item.question_count - item.correct_count }} 题
                </span>
              </q-item-label>
              <q-item-label caption class="text-grey">
                {{ formatDate(item.create_time) }}
              </q-item-label>
            </q-item-section>

            <q-item-section side>
              <div class="row items-center gap-2">
                <q-chip
                  :color="getRateColor(item.correct_rate)"
                  text-color="white"
                  size="sm"
                >
                  {{ getRateLabel(item.correct_rate) }}
                </q-chip>
                <q-btn
                  flat
                  round
                  dense
                  color="negative"
                  icon="delete"
                  @click="deleteHistory(item)"
                />
              </div>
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
            @update:model-value="loadHistory"
          />
        </div>
      </q-card-section>
    </q-card>
  </q-page>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import axios from 'axios'
import { useQuasar } from 'quasar'

const $q = useQuasar()

const loading = ref(false)
const history = ref([])
const stats = ref({
  total_sessions: 0,
  total_questions: 0,
  total_correct: 0,
  overall_correct_rate: 0,
  subject_stats: []
})
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const selectedHistory = ref([])

const subjectStats = computed(() => stats.value.subject_stats || [])

const loadHistory = async () => {
  loading.value = true
  try {
    const response = await axios.get('/practice/history/list', {
      params: {
        page: page.value,
        page_size: pageSize.value
      }
    })
    history.value = response.data.items
    total.value = response.data.total
  } catch (error) {
    console.error('获取练习历史失败:', error)
    $q.notify({
      type: 'negative',
      message: '获取练习历史失败'
    })
  } finally {
    loading.value = false
  }
}

const loadStats = async () => {
  try {
    const response = await axios.get('/practice/stats')
    stats.value = response.data
  } catch (error) {
    console.error('获取练习统计失败:', error)
  }
}

const getSubjectLabel = (subject) => {
  const map = { subject1: '科目一', subject4: '科目四' }
  return map[subject] || subject || '综合练习'
}

const calculateRate = (correct, total) => {
  if (total === 0) return 0
  return Math.round(correct / total * 100)
}

const getRateColor = (rate) => {
  if (rate >= 80) return 'positive'
  if (rate >= 60) return 'warning'
  return 'negative'
}

const getRateLabel = (rate) => {
  if (rate >= 80) return '优秀'
  if (rate >= 60) return '及格'
  return '需加强'
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const deleteHistory = async (item) => {
  $q.dialog({
    title: '确认删除',
    message: '确定要删除这条练习记录吗？此操作不可恢复。',
    cancel: true,
    persistent: true
  }).onOk(async () => {
    try {
      await axios.delete(`/practice/history/${item.id}`)
      $q.notify({
        type: 'positive',
        message: '删除成功'
      })
      loadHistory()
      loadStats()
    } catch (error) {
      console.error('删除练习记录失败:', error)
      $q.notify({
        type: 'negative',
        message: '删除失败，请稍后重试'
      })
    }
  })
}

const batchDeleteHistory = async () => {
  if (selectedHistory.value.length === 0) return
  
  $q.dialog({
    title: '确认批量删除',
    message: `确定要删除选中的 ${selectedHistory.value.length} 条练习记录吗？此操作不可恢复。`,
    cancel: true,
    persistent: true
  }).onOk(async () => {
    try {
      await axios.post('/practice/history/batch-delete', {
        ids: selectedHistory.value
      })
      $q.notify({
        type: 'positive',
        message: '批量删除成功'
      })
      selectedHistory.value = []
      loadHistory()
      loadStats()
    } catch (error) {
      console.error('批量删除练习记录失败:', error)
      $q.notify({
        type: 'negative',
        message: '批量删除失败，请稍后重试'
      })
    }
  })
}

onMounted(() => {
  loadHistory()
  loadStats()
})
</script>

<style scoped>
.practice-history-page {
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
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.stats-card {
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 15px;
  text-align: center;
  margin-top: 15px;
}

.stat-item {
  padding: 10px;
}

.stat-value {
  font-size: 1.8em;
  font-weight: bold;
  color: var(--q-primary);
}

.stat-label {
  color: #666;
  margin-top: 5px;
  font-size: 14px;
}

.subject-stats {
  margin-top: 15px;
}

.subject-stat-item {
  padding: 15px;
  margin-bottom: 15px;
  background-color: #f9f9f9;
  border-radius: 8px;
}

.subject-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.subject-name {
  font-weight: 500;
  font-size: 16px;
}

.subject-rate {
  font-size: 18px;
  font-weight: bold;
  color: var(--q-primary);
}

.subject-progress {
  height: 8px;
  border-radius: 4px;
}

.subject-detail {
  display: flex;
  gap: 20px;
  margin-top: 10px;
  font-size: 13px;
  color: #666;
}

.history-list-card {
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.history-item {
  padding: 15px;
}

.history-item .q-item__section:first-child {
  flex: 0 0 auto;
  width: 40px;
  padding-right: 10px;
}

.subject-badge {
  display: inline-block;
  padding: 2px 8px;
  background-color: #e3f2fd;
  color: #1976d2;
  border-radius: 4px;
  font-size: 12px;
  margin-right: 10px;
}

.question-count {
  font-weight: 500;
}

.correct-info {
  color: #666;
}

.pagination-section {
  display: flex;
  justify-content: center;
}

@media (max-width: 768px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .subject-detail {
    flex-direction: column;
    gap: 5px;
  }
}
</style>
