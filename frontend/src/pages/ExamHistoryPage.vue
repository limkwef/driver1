<template>
  <q-page class="exam-history-page">
    <q-card class="card-shadow">
      <q-card-section>
        <div class="text-h4 q-mb-md">考试记录</div>
        <p class="text-grey-7">查看您的模拟考试历史记录</p>
      </q-card-section>

      <q-card-section>
        <div class="row q-col-gutter-md q-mb-md">
          <div class="col-12 col-md-4">
            <q-select
              v-model="filter.examType"
              label="考试类型"
              :options="examTypeOptions"
              outlined
              clearable
              @update:model-value="loadHistory"
            />
          </div>
          <div class="col-12 col-md-4">
            <q-select
              v-model="filter.passStatus"
              label="通过状态"
              :options="passStatusOptions"
              outlined
              clearable
              @update:model-value="loadHistory"
            />
          </div>
        </div>
      </q-card-section>

      <q-separator />

      <q-card-section v-if="!loading && history.length > 0">
        <q-list separator>
          <q-item v-for="exam in history" :key="exam.id" class="exam-item">
            <q-item-section avatar>
              <q-avatar
                :color="exam.is_passed ? 'positive' : 'negative'"
                text-color="white"
                size="50px"
              >
                <div class="text-weight-bold">{{ exam.user_score }}</div>
              </q-avatar>
            </q-item-section>

            <q-item-section>
              <q-item-label class="text-weight-medium">
                {{ exam.exam_type === 'subject1' ? '科目一' : '科目四' }}模拟考试
              </q-item-label>
              <q-item-label caption>
                <div class="row q-gutter-sm">
                  <span>
                    <q-icon name="quiz" size="16px" />
                    共{{ exam.question_count }}题
                  </span>
                  <span>
                    <q-icon name="timer" size="16px" />
                    {{ exam.duration }}分钟
                  </span>
                  <span>
                    <q-icon name="event" size="16px" />
                    {{ formatDateTime(exam.start_time) }}
                  </span>
                </div>
              </q-item-label>
            </q-item-section>

            <q-item-section side>
              <div class="column items-end">
                <q-badge
                  :color="exam.is_passed ? 'positive' : 'negative'"
                  :label="exam.is_passed ? '通过' : '未通过'"
                  class="q-mb-sm"
                />
                <div class="row q-gutter-xs">
                  <q-btn
                    flat
                    color="primary"
                    label="查看详情"
                    size="sm"
                    @click="viewDetail(exam.id)"
                  />
                  <q-btn
                    flat
                    color="negative"
                    label="删除"
                    size="sm"
                    @click="deleteExam(exam.id)"
                  />
                </div>
              </div>
            </q-item-section>
          </q-item>
        </q-list>

        <div class="row justify-center q-mt-lg">
          <q-pagination
            v-model="pagination.page"
            :max="maxPage"
            :max-pages="6"
            boundary-numbers
            @update:model-value="loadHistory"
          />
        </div>
      </q-card-section>

      <q-card-section v-else-if="!loading && history.length === 0" class="text-center q-py-xl">
        <q-icon name="history" size="64px" color="grey-5" />
        <div class="text-h6 text-grey q-mt-md">暂无考试记录</div>
        <div class="text-caption text-grey">开始您的第一次模拟考试吧</div>
        <q-btn
          label="开始考试"
          color="primary"
          class="q-mt-md"
          @click="goToExam"
        />
      </q-card-section>

      <q-inner-loading :showing="loading">
        <q-spinner-gears size="50px" color="primary" />
      </q-inner-loading>
    </q-card>
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()

const loading = ref(false)
const history = ref([])
const total = ref(0)

const filter = ref({
  examType: null,
  passStatus: null
})

const loadFilters = () => {
  const savedFilters = localStorage.getItem('examHistoryFilters')
  if (savedFilters) {
    filter.value = JSON.parse(savedFilters)
  }
}

const saveFilters = () => {
  localStorage.setItem('examHistoryFilters', JSON.stringify(filter.value))
}

const pagination = ref({
  page: 1,
  pageSize: 10
})

const examTypeOptions = [
  { label: '科目一', value: 'subject1' },
  { label: '科目四', value: 'subject4' }
]

const passStatusOptions = [
  { label: '已通过', value: true },
  { label: '未通过', value: false }
]

const maxPage = computed(() => {
  return Math.ceil(total.value / pagination.value.pageSize) || 1
})

const loadHistory = async () => {
  // 保存筛选状态
  saveFilters()
  
  loading.value = true
  try {
    const params = {
      page: pagination.value.page,
      page_size: pagination.value.pageSize
    }

    if (filter.value.examType) {
      params.exam_type = filter.value.examType.value
    }
    if (filter.value.passStatus !== null) {
      params.is_passed = filter.value.passStatus.value
    }

    const response = await axios.get('/practice/exam/history', { params })
    history.value = response.data.items || []
    total.value = response.data.total || 0
  } catch (err) {
    console.error('加载考试记录失败:', err)
  } finally {
    loading.value = false
  }
}

const viewDetail = (sessionId) => {
  router.push({
    path: '/exam-result',
    query: { session_id: sessionId }
  })
}

const goToExam = () => {
  router.push('/exam')
}

const deleteExam = async (sessionId) => {
  if (!confirm('确定要删除这条考试记录吗？')) {
    return
  }

  try {
    await axios.delete(`/practice/exam/${sessionId}`)
    alert('删除成功')
    loadHistory()
  } catch (err) {
    console.error('删除考试记录失败:', err)
    alert('删除失败，请稍后重试')
  }
}

const formatDateTime = (timeStr) => {
  if (!timeStr) return ''
  const date = new Date(timeStr)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

onMounted(() => {
  loadFilters()
  loadHistory()
})
</script>

<style scoped>
.exam-history-page {
  padding: 20px;
  max-width: 900px;
  margin: 0 auto;
}

.card-shadow {
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.exam-item {
  padding: 15px;
}

.exam-item:hover {
  background-color: #f9f9f9;
}
</style>
