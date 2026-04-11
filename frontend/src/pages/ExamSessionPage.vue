<template>
  <q-page class="exam-session-page">
    <q-card v-if="!loading" class="card-shadow">
      <q-card-section class="bg-primary text-white">
        <div class="row items-center justify-between">
          <div>
            <div class="text-h6">
              {{ examInfo.exam_type === 'subject1' ? '科目一' : '科目四' }}模拟考试
            </div>
            <div class="text-caption">
              共 {{ questions.length }} 题，满分100分，90分及格
            </div>
          </div>
          <div class="text-right">
            <div class="text-h4">{{ formatTime(remainingTime) }}</div>
            <div class="text-caption">剩余时间</div>
          </div>
        </div>
      </q-card-section>

      <q-linear-progress
        :value="progress"
        color="primary"
        class="q-mt-sm"
      />

      <div class="row">
        <div class="col-12 col-md-8">
          <q-card-section>
            <div class="question-header">
              <div class="question-type-tag" :class="getQuestionTypeClass(currentQuestion.question_type)">
                {{ getQuestionTypeText(currentQuestion.question_type) }}
              </div>
              <div class="question-counter">
                第 {{ currentIndex + 1 }} 题 / 共 {{ questions.length }} 题
              </div>
            </div>

            <div class="question-content">
              {{ currentQuestion.content }}
            </div>

            <div class="question-options">
              <template v-if="currentQuestion.question_type === 'single_choice'">
                <q-radio
                  v-for="(option, key) in currentQuestion.options"
                  :key="key"
                  v-model="answers[currentIndex]"
                  :val="key"
                  :label="`${key}. ${option}`"
                  class="option-item"
                  :class="{ 'answered': answers[currentIndex] }"
                />
              </template>

              <template v-else-if="currentQuestion.question_type === 'multiple_choice'">
                <q-checkbox
                  v-for="(option, key) in currentQuestion.options"
                  :key="key"
                  v-model="answers[currentIndex]"
                  :val="key"
                  :label="`${key}. ${option}`"
                  class="option-item"
                  :class="{ 'answered': answers[currentIndex] && answers[currentIndex].length > 0 }"
                />
              </template>

              <template v-else-if="currentQuestion.question_type === 'judgment'">
                <q-radio
                  v-model="answers[currentIndex]"
                  val="true"
                  label="正确"
                  class="option-item"
                  :class="{ 'answered': answers[currentIndex] }"
                />
                <q-radio
                  v-model="answers[currentIndex]"
                  val="false"
                  label="错误"
                  class="option-item"
                  :class="{ 'answered': answers[currentIndex] }"
                />
              </template>
            </div>
          </q-card-section>

          <q-card-section class="action-buttons">
            <q-btn
              label="上一题"
              flat
              color="primary"
              :disabled="currentIndex === 0"
              @click="prevQuestion"
            />
            <q-btn
              label="下一题"
              color="primary"
              :disabled="currentIndex === questions.length - 1"
              @click="nextQuestion"
            />
            <q-btn
              v-if="currentIndex === questions.length - 1"
              label="交卷"
              color="positive"
              @click="submitExam"
            />
          </q-card-section>
        </div>

        <div class="col-12 col-md-4">
          <q-card-section>
            <div class="text-subtitle1 q-mb-md">答题卡</div>
            <div class="question-nav">
              <q-btn
                v-for="(question, index) in questions"
                :key="index"
                :label="index + 1"
                :color="getQuestionNavColor(index)"
                :outline="false"
                size="sm"
                class="nav-btn"
                @click="goToQuestion(index)"
              />
            </div>

            <div class="q-mt-md">
              <div class="row q-col-gutter-sm">
                <div class="col-6">
                  <q-badge color="grey" label="未作答" />
                </div>
                <div class="col-6">
                  <q-badge color="primary" label="已作答" />
                </div>
              </div>
            </div>

            <q-separator class="q-my-md" />

            <div class="text-caption text-grey">
              <div>已答：{{ answeredCount }} 题</div>
              <div>未答：{{ questions.length - answeredCount }} 题</div>
            </div>

            <q-btn
              label="交卷"
              color="positive"
              class="full-width q-mt-md"
              @click="confirmSubmit"
            />
          </q-card-section>
        </div>
      </div>
    </q-card>

    <q-inner-loading :showing="loading">
      <q-spinner-gears size="50px" color="primary" />
    </q-inner-loading>

    <q-dialog v-model="showSubmitDialog" no-focus>
      <q-card>
        <q-card-section>
          <div class="text-h6">确认交卷</div>
        </q-card-section>

        <q-card-section>
          <p>您已完成 {{ answeredCount }} / {{ questions.length }} 题</p>
          <p v-if="answeredCount < questions.length" class="text-negative">
            还有 {{ questions.length - answeredCount }} 题未作答，确定要交卷吗？
          </p>
        </q-card-section>

        <q-card-actions align="right">
          <q-btn flat label="取消" color="primary" v-close-popup />
          <q-btn label="确认交卷" color="positive" @click="submitExam" />
        </q-card-actions>
      </q-card>
    </q-dialog>
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute, onBeforeRouteLeave } from 'vue-router'
import axios from 'axios'

const router = useRouter()
const route = useRoute()

const loading = ref(true)
const sessionId = ref(null)
const questions = ref([])
const currentIndex = ref(0)
const answers = ref([])
const remainingTime = ref(0)
const timer = ref(null)
const showSubmitDialog = ref(false)
const isExamFinished = ref(false)

const examInfo = ref({
  exam_type: 'subject1',
  time_limit: 45
})

const currentQuestion = computed(() => {
  return questions.value[currentIndex.value] || {}
})

const progress = computed(() => {
  if (questions.value.length === 0) return 0
  return (currentIndex.value + 1) / questions.value.length
})

const answeredCount = computed(() => {
  return answers.value.filter(answer => {
    if (Array.isArray(answer)) {
      return answer.length > 0
    }
    return answer !== null && answer !== undefined
  }).length
})

onBeforeRouteLeave(() => {
  if (!isExamFinished.value) {
    const answer = confirm('考试进行中，确定要退出吗？退出后将无法继续答题。')
    if (!answer) {
      return false
    }
  }
})

const loadExamSession = async () => {
  loading.value = true
  try {
    sessionId.value = route.query.session_id
    examInfo.value.exam_type = route.query.exam_type || 'subject1'
    examInfo.value.time_limit = parseInt(route.query.time_limit) || 45

    remainingTime.value = examInfo.value.time_limit * 60

    // 从路由参数获取题目列表
    const questionsFromRoute = route.query.questions
    if (questionsFromRoute) {
      questions.value = JSON.parse(questionsFromRoute)
    } else {
      // 如果路由参数中没有题目，从API获取
      const response = await axios.get(`/practice/exam/${sessionId.value}/questions`)
      questions.value = response.data.questions || []
    }

    answers.value = questions.value.map(q => {
      if (q.question_type === 'multiple_choice') {
        return []
      }
      return null
    })

    startTimer()
  } catch (err) {
    console.error('加载考试失败:', err)
    alert('加载考试失败，请稍后重试')
    router.back()
  } finally {
    loading.value = false
  }
}

const startTimer = () => {
  timer.value = setInterval(() => {
    if (remainingTime.value > 0) {
      remainingTime.value--
    } else {
      clearInterval(timer.value)
      isExamFinished.value = true
      alert('考试时间已到，系统将自动交卷')
      submitExam()
    }
  }, 1000)
}

const formatTime = (seconds) => {
  const minutes = Math.floor(seconds / 60)
  const secs = seconds % 60
  return `${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`
}

const prevQuestion = () => {
  if (currentIndex.value > 0) {
    currentIndex.value--
  }
}

const nextQuestion = () => {
  if (currentIndex.value < questions.value.length - 1) {
    currentIndex.value++
  }
}

const goToQuestion = (index) => {
  currentIndex.value = index
}

const getQuestionNavColor = (index) => {
  const answer = answers.value[index]
  if (Array.isArray(answer)) {
    return answer.length > 0 ? 'primary' : 'grey'
  }
  return answer ? 'primary' : 'grey'
}

const confirmSubmit = () => {
  showSubmitDialog.value = true
}

const submitExam = async () => {
  showSubmitDialog.value = false
  loading.value = true

  try {
    for (let i = 0; i < questions.value.length; i++) {
      let answer = answers.value[i]
      if (Array.isArray(answer)) {
        answer = answer.sort().join(',')
      }

      if (answer) {
        await axios.post('/practice/exam/submit', {
          exam_session_id: sessionId.value,
          question_order: i + 1,
          user_answer: answer
        })
      }
    }

    await axios.post(`/practice/exam/finish/${sessionId.value}`)

    isExamFinished.value = true

    router.push({
      path: '/exam-result',
      query: {
        session_id: sessionId.value
      }
    })
  } catch (err) {
    console.error('交卷失败:', err)
    alert('交卷失败，请稍后重试')
  } finally {
    loading.value = false
  }
}

const getQuestionTypeText = (type) => {
  const typeMap = {
    'single_choice': '单选题',
    'multiple_choice': '多选题',
    'judgment': '判断题'
  }
  return typeMap[type] || type
}

const getQuestionTypeClass = (type) => {
  const classMap = {
    'single_choice': 'type-single',
    'multiple_choice': 'type-multiple',
    'judgment': 'type-judgment'
  }
  return classMap[type] || ''
}

onMounted(() => {
  loadExamSession()
})

onUnmounted(() => {
  if (timer.value) {
    clearInterval(timer.value)
  }
})
</script>

<style scoped>
.exam-session-page {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.card-shadow {
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.question-header {
  display: flex;
  justify-content: space-between;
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

.type-single {
  background-color: #2196f3;
}

.type-multiple {
  background-color: #4caf50;
}

.type-judgment {
  background-color: #ff9800;
}

.question-counter {
  font-size: 16px;
  color: #666;
}

.question-content {
  font-size: 16px;
  line-height: 1.6;
  margin-bottom: 25px;
  padding: 15px;
  background-color: #f9f9f9;
  border-radius: 8px;
}

.question-options {
  margin-bottom: 25px;
}

.option-item {
  display: block;
  margin-bottom: 10px;
  padding: 10px;
  background-color: #f5f5f5;
  border-radius: 6px;
  transition: all 0.3s;
}

.option-item:hover {
  background-color: #e8e8e8;
}

.option-item.answered {
  background-color: #e3f2fd;
  border-left: 3px solid #2196f3;
}

.action-buttons {
  display: flex;
  gap: 15px;
  justify-content: center;
  padding-top: 20px;
  border-top: 1px solid #eee;
}

.question-nav {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 8px;
}

.nav-btn {
  min-width: 36px;
  height: 36px;
}

.full-width {
  width: 100%;
}

@media (max-width: 768px) {
  .action-buttons {
    flex-direction: column;
  }

  .action-buttons .q-btn {
    width: 100%;
  }
}
</style>
