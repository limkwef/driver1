<template>
  <q-page class="exam-result-page">
    <q-card v-if="!loading" class="card-shadow">
      <q-card-section class="text-center" :class="result.is_passed ? 'bg-positive' : 'bg-negative'" style="color: white;">
        <div class="text-h4 q-mb-md">
          {{ result.is_passed ? '恭喜通过！' : '未能通过' }}
        </div>
        <div class="text-h2 text-weight-bold">
          {{ result.user_score }}分
        </div>
        <div class="text-caption q-mt-sm">
          及格分数：{{ result.passing_score }}分
        </div>
      </q-card-section>

      <q-card-section>
        <div class="result-stats">
          <div class="stat-item">
            <q-icon name="quiz" size="32px" color="primary" />
            <div class="stat-value">{{ result.question_count }}</div>
            <div class="stat-label">总题数</div>
          </div>
          <div class="stat-item">
            <q-icon name="check_circle" size="32px" color="positive" />
            <div class="stat-value text-positive">{{ result.correct_count }}</div>
            <div class="stat-label">答对题数</div>
          </div>
          <div class="stat-item">
            <q-icon name="cancel" size="32px" color="negative" />
            <div class="stat-value text-negative">{{ result.wrong_count }}</div>
            <div class="stat-label">答错题数</div>
          </div>
          <div class="stat-item">
            <q-icon name="timer" size="32px" color="orange" />
            <div class="stat-value">{{ formatDuration(result.duration) }}</div>
            <div class="stat-label">考试用时</div>
          </div>
        </div>
      </q-card-section>

      <q-separator />

      <q-card-section>
        <div class="row items-center justify-between q-mb-md">
          <div class="text-h6">答题详情</div>
          <q-btn-toggle
            v-model="showMode"
            toggle-color="primary"
            :options="[
              { label: '全部', value: 'all' },
              { label: '错题', value: 'wrong' },
              { label: '正确', value: 'correct' }
            ]"
          />
        </div>

        <q-list separator>
          <q-expansion-item
            v-for="(item, index) in filteredQuestions"
            :key="index"
            :header-class="item.is_correct ? 'bg-green-1' : 'bg-red-1'"
          >
            <template v-slot:header>
              <q-item-section avatar>
                <q-avatar
                  :color="item.is_correct ? 'positive' : 'negative'"
                  text-color="white"
                  size="32px"
                >
                  {{ item.is_correct ? '✓' : '✗' }}
                </q-avatar>
              </q-item-section>

              <q-item-section>
                <q-item-label class="text-weight-medium">
                  第{{ item.question_order }}题
                </q-item-label>
                <q-item-label caption lines="2">
                  {{ item.question.content }}
                </q-item-label>
              </q-item-section>

              <q-item-section side>
                <q-badge
                  :color="item.is_correct ? 'positive' : 'negative'"
                  :label="item.is_correct ? '+1分' : '0分'"
                />
              </q-item-section>
            </template>

            <q-card>
              <q-card-section>
                <div class="question-detail">
                  <div class="detail-item">
                    <strong>题目类型：</strong>
                    {{ getQuestionTypeText(item.question.question_type) }}
                  </div>
                  <div class="detail-item">
                    <strong>您的答案：</strong>
                    <span :class="item.is_correct ? 'text-positive' : 'text-negative'">
                      {{ formatAnswer(item.user_answer, item.question.question_type) }}
                    </span>
                  </div>
                  <div class="detail-item">
                    <strong>正确答案：</strong>
                    <span class="text-positive">
                      {{ formatAnswer(item.correct_answer, item.question.question_type) }}
                    </span>
                  </div>
                  <div v-if="item.question.explanation" class="detail-item">
                    <strong>解析：</strong>
                    {{ item.question.explanation }}
                  </div>
                </div>
              </q-card-section>
            </q-card>
          </q-expansion-item>
        </q-list>
      </q-card-section>

      <q-card-section class="action-buttons">
        <q-btn
          label="返回考试中心"
          flat
          color="primary"
          @click="goToExam"
        />
        <q-btn
          label="再考一次"
          color="primary"
          @click="retakeExam"
        />
      </q-card-section>
    </q-card>

    <q-inner-loading :showing="loading">
      <q-spinner-gears size="50px" color="primary" />
    </q-inner-loading>
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import axios from 'axios'

const router = useRouter()
const route = useRoute()

const loading = ref(true)
const sessionId = ref(null)
const result = ref({
  session_id: 0,
  exam_type: 'subject1',
  question_count: 0,
  correct_count: 0,
  wrong_count: 0,
  user_score: 0,
  passing_score: 90,
  is_passed: false,
  duration: 0,
  start_time: '',
  end_time: ''
})
const questions = ref([])
const showMode = ref('all')

const filteredQuestions = computed(() => {
  console.log('当前筛选模式:', showMode.value)
  console.log('题目总数:', questions.value.length)
  
  let result
  if (showMode.value === 'all') {
    result = questions.value
  } else if (showMode.value === 'wrong') {
    result = questions.value.filter(q => !q.is_correct)
  } else {
    result = questions.value.filter(q => q.is_correct)
  }
  
  console.log('筛选结果数量:', result.length)
  return result
})

const loadResult = async () => {
  loading.value = true
  try {
    sessionId.value = route.query.session_id
    const response = await axios.get(`/practice/exam/${sessionId.value}/detail`)
    
    console.log('API响应:', response.data)
    
    result.value = response.data.result
    
    if (response.data.questions && Array.isArray(response.data.questions)) {
      questions.value = response.data.questions.map((q, index) => ({
        ...q,
        question_order: index + 1
      }))
      console.log('加载的题目数量:', questions.value.length)
    } else {
      questions.value = []
      console.log('未找到题目数据')
    }
  } catch (err) {
    console.error('加载考试结果失败:', err)
    alert('加载考试结果失败，请稍后重试')
    router.back()
  } finally {
    loading.value = false
  }
}

const goToExam = () => {
  router.push('/exam')
}

const retakeExam = () => {
  router.push('/exam')
}

const formatDuration = (seconds) => {
  const minutes = Math.floor(seconds / 60)
  const secs = seconds % 60
  return `${minutes}:${secs.toString().padStart(2, '0')}`
}

const getQuestionTypeText = (type) => {
  const typeMap = {
    'single_choice': '单选题',
    'multiple_choice': '多选题',
    'judgment': '判断题'
  }
  return typeMap[type] || type
}

const formatAnswer = (answer, type) => {
  if (!answer) return '未作答'
  
  if (type === 'judgment') {
    return answer === 'true' ? '正确' : '错误'
  }
  
  if (answer.includes(',')) {
    return answer.split(',').join('、')
  }
  
  return answer
}

onMounted(() => {
  loadResult()
})
</script>

<style scoped>
.exam-result-page {
  padding: 20px;
  max-width: 900px;
  margin: 0 auto;
}

.card-shadow {
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.result-stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
  gap: 20px;
  text-align: center;
  padding: 20px 0;
}

.stat-item {
  padding: 15px;
  background-color: #f9f9f9;
  border-radius: 8px;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  margin: 10px 0 5px;
}

.stat-label {
  font-size: 14px;
  color: #666;
}

.question-detail {
  padding: 10px;
}

.detail-item {
  margin-bottom: 10px;
  line-height: 1.6;
}

.action-buttons {
  display: flex;
  gap: 15px;
  justify-content: center;
  padding-top: 20px;
  border-top: 1px solid #eee;
}

@media (max-width: 768px) {
  .result-stats {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .action-buttons {
    flex-direction: column;
  }
  
  .action-buttons .q-btn {
    width: 100%;
  }
}
</style>
