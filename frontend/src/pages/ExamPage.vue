<template>
  <q-page class="exam-page">
    <q-card class="card-shadow">
      <q-card-section>
        <div class="text-h4 q-mb-md">模拟考试</div>
        <p class="text-grey-7">选择考试类型，开始模拟考试</p>
      </q-card-section>

      <q-tabs
        v-model="selectedTab"
        class="text-primary"
      >
        <q-tab name="subject1" label="科目一" />
        <q-tab name="subject4" label="科目四" />
      </q-tabs>

      <q-separator />

      <q-tab-panels v-model="selectedTab" animated>
        <q-tab-panel name="subject1">
          <div class="exam-info">
            <div class="info-item">
              <q-icon name="school" size="24px" color="primary" />
              <div>
                <div class="text-weight-bold">科目一</div>
                <div class="text-caption text-grey">道路交通安全法律、法规和相关知识</div>
              </div>
            </div>
            <div class="info-item">
              <q-icon name="quiz" size="24px" color="orange" />
              <div>
                <div class="text-weight-bold">题目数量</div>
                <div class="text-caption text-grey">默认100题，可自定义</div>
              </div>
            </div>
            <div class="info-item">
              <q-icon name="timer" size="24px" color="green" />
              <div>
                <div class="text-weight-bold">考试时间</div>
                <div class="text-caption text-grey">默认45分钟，可自定义</div>
              </div>
            </div>
            <div class="info-item">
              <q-icon name="emoji_events" size="24px" color="purple" />
              <div>
                <div class="text-weight-bold">及格分数</div>
                <div class="text-caption text-grey">90分及格（满分100分）</div>
              </div>
            </div>
          </div>
        </q-tab-panel>

        <q-tab-panel name="subject4">
          <div class="exam-info">
            <div class="info-item">
              <q-icon name="school" size="24px" color="primary" />
              <div>
                <div class="text-weight-bold">科目四</div>
                <div class="text-caption text-grey">安全文明驾驶常识</div>
              </div>
            </div>
            <div class="info-item">
              <q-icon name="quiz" size="24px" color="orange" />
              <div>
                <div class="text-weight-bold">题目数量</div>
                <div class="text-caption text-grey">默认50题，可自定义</div>
              </div>
            </div>
            <div class="info-item">
              <q-icon name="timer" size="24px" color="green" />
              <div>
                <div class="text-weight-bold">考试时间</div>
                <div class="text-caption text-grey">默认45分钟，可自定义</div>
              </div>
            </div>
            <div class="info-item">
              <q-icon name="emoji_events" size="24px" color="purple" />
              <div>
                <div class="text-weight-bold">及格分数</div>
                <div class="text-caption text-grey">90分及格（满分100分）</div>
              </div>
            </div>
          </div>
        </q-tab-panel>
      </q-tab-panels>

      <q-card-section>
        <div class="exam-settings">
          <div class="row q-col-gutter-md">
            <div class="col-12 col-md-6">
              <q-select
                v-model="examConfig.questionCount"
                label="题目数量"
                :options="questionCountOptions"
                outlined
              />
              <q-input
                v-if="examConfig.questionCount?.value === 'custom'"
                v-model.number="customQuestionCount"
                label="自定义题目数量"
                type="number"
                :min="1"
                :max="120"
                outlined
                class="q-mt-sm"
              />
            </div>
            <div class="col-12 col-md-6">
              <q-select
                v-model="examConfig.timeLimit"
                label="考试时间（分钟）"
                :options="timeLimitOptions"
                outlined
              />
              <q-input
                v-if="examConfig.timeLimit?.value === 'custom'"
                v-model.number="customTimeLimit"
                label="自定义考试时间（分钟）"
                type="number"
                :min="1"
                :max="120"
                outlined
                class="q-mt-sm"
              />
            </div>
          </div>

          <div class="q-mt-md">
            <q-btn
              label="开始考试"
              color="primary"
              size="lg"
              class="full-width"
              :loading="loading"
              @click="startExam"
            />
          </div>
        </div>
      </q-card-section>

    </q-card>
  </q-page>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()

const loading = ref(false)
const selectedTab = ref('subject1')

const examConfig = ref({
  questionCount: { label: '100题', value: 100 },
  timeLimit: { label: '45分钟', value: 45 }
})

const questionCountOptions = [
  { label: '50题', value: 50 },
  { label: '100题', value: 100 },
  { label: '自定义', value: 'custom' }
]

const timeLimitOptions = [
  { label: '30分钟', value: 30 },
  { label: '45分钟', value: 45 },
  { label: '60分钟', value: 60 },
  { label: '自定义', value: 'custom' }
]

const customQuestionCount = ref(100)
const customTimeLimit = ref(45)

const startExam = async () => {
  // 前端验证
  if (examConfig.value.questionCount.value === 'custom') {
    if (customQuestionCount.value < 1) {
      alert('题目数量必须大于0')
      return
    }
  }

  if (examConfig.value.timeLimit.value === 'custom') {
    if (customTimeLimit.value < 1) {
      alert('考试时间必须大于0')
      return
    }
  }

  loading.value = true
  try {
    let questionCount = examConfig.value.questionCount.value
    if (questionCount === 'custom') {
      questionCount = customQuestionCount.value
    }

    let timeLimit = examConfig.value.timeLimit.value
    if (timeLimit === 'custom') {
      timeLimit = customTimeLimit.value
    }

    const response = await axios.post('/practice/exam/start', {
      exam_type: selectedTab.value,
      question_count: questionCount,
      time_limit: timeLimit
    })

    router.push({
      path: '/exam-session',
      query: {
        session_id: response.data.session_id,
        exam_type: selectedTab.value,
        time_limit: timeLimit,
        questions: JSON.stringify(response.data.questions)
      }
    })
  } catch (err) {
    console.error('开始考试失败:', err)
    let errorMessage = '开始考试失败，请稍后重试'
    if (err.response?.data?.detail) {
      errorMessage = typeof err.response.data.detail === 'string' 
        ? err.response.data.detail 
        : JSON.stringify(err.response.data.detail)
    }
    alert(errorMessage)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  // 考试记录已移除，侧边栏有专门的考试记录入口
})
</script>

<style scoped>
.exam-page {
  padding: 20px;
  padding-bottom: 80px; /* 为底部导航栏留出空间 */
  max-width: 900px;
  margin: 0 auto;
}

.card-shadow {
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.exam-info {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-bottom: 20px;
}

.info-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 15px;
  background-color: #f9f9f9;
  border-radius: 8px;
}

.exam-settings {
  max-width: 500px;
  margin: 0 auto;
}

.full-width {
  width: 100%;
}
</style>
