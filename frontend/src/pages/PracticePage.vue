<template>
  <q-page class="practice-page">
    <!-- 练习设置页面 -->
    <q-card v-if="!practiceStore.isPracticing" class="card-shadow">
      <q-banner>
        <div class="text-h4">开始练习</div>
      </q-banner>

      <q-card-section>
        <div class="practice-settings">
          <q-select
            v-model="practiceStore.practiceConfig.subject"
            label="选择科目"
            :options="practiceStore.subjectOptions"
            class="w-full mb-4"
          />
          <q-select
            v-model="practiceStore.practiceConfig.questionCount"
            label="题目数量"
            :options="practiceStore.countOptions"
            class="w-full mb-4"
          />
          <q-input
            v-if="practiceStore.practiceConfig.questionCount?.value === 'custom'"
            v-model.number="practiceStore.customQuestionCount"
            label="自定义数量"
            type="number"
            :min="1"
            :max="100"
            class="w-full mb-4"
          />
          <div class="flex flex-wrap justify-center gap-4 q-mt-md">
            <q-btn
              label="开始练习"
              color="primary"
              size="lg"
              class="flex-1 min-w-[200px]"
              :loading="practiceStore.loading"
              @click="startPractice"
            />
            <q-btn
              label="错题集"
              icon="error_outline"
              color="negative"
              size="sm"
              flat
              to="/wrong-questions"
            />
            <q-btn
              label="收藏集"
              icon="star_outline"
              color="warning"
              size="sm"
              flat
              to="/favorites"
            />
          </div>
        </div>
      </q-card-section>
    </q-card>

    <!-- 刷题页面 -->
    <q-card v-else class="card-shadow">
      <!-- 进度条 -->
      <q-linear-progress
        :value="practiceStore.currentProgress"
        color="primary"
        class="q-mt-sm"
      />

      <q-card-section>
        <!-- 题目信息 -->
        <div class="question-header">
          <div class="question-type-tag" :class="practiceStore.getQuestionTypeClass(practiceStore.currentQuestion.question_type)">
            {{ practiceStore.getQuestionTypeText(practiceStore.currentQuestion.question_type) }}
          </div>
          <div class="question-counter">
            {{ practiceStore.currentIndex + 1 }} / {{ practiceStore.questions.length }}
          </div>
        </div>

        <!-- 题目内容 -->
        <div class="question-content">
          {{ practiceStore.currentQuestion.content }}
        </div>

        <!-- 选项 -->
        <div class="question-options">
          <!-- 单选题 -->
          <template v-if="practiceStore.currentQuestion.question_type === 'single_choice'">
            <q-radio
              v-for="(option, key) in practiceStore.currentQuestion.options"
              :key="key"
              v-model="practiceStore.currentAnswer"
              :val="key"
              :label="`${key}. ${option}`"
              class="option-item"
            />
          </template>

          <!-- 多选题 -->
          <template v-else-if="practiceStore.currentQuestion.question_type === 'multiple_choice'">
            <q-checkbox
              v-for="(option, key) in practiceStore.currentQuestion.options"
              :key="key"
              v-model="practiceStore.currentAnswer"
              :val="key"
              :label="`${key}. ${option}`"
              class="option-item"
            />
          </template>

          <!-- 判断题 -->
          <template v-else-if="practiceStore.currentQuestion.question_type === 'judgment'">
            <q-radio
              v-model="practiceStore.currentAnswer"
              val="true"
              label="正确"
              class="option-item"
            />
            <q-radio
              v-model="practiceStore.currentAnswer"
              val="false"
              label="错误"
              class="option-item"
            />
          </template>
        </div>

        <!-- 答案反馈 -->
        <div v-if="practiceStore.showResult" class="answer-feedback" :class="{ correct: practiceStore.isCorrect, wrong: !practiceStore.isCorrect }">
          <div class="feedback-title">
            {{ practiceStore.isCorrect ? '✓ 回答正确' : '✗ 回答错误' }}
          </div>
          <div class="correct-answer">
            正确答案：{{ practiceStore.formatAnswer(practiceStore.currentQuestion.correct_answer) }}
          </div>
          <div class="explanation">
            <strong>解析：</strong>{{ practiceStore.currentQuestion.explanation || '暂无解析' }}
          </div>
        </div>
      </q-card-section>

      <!-- 操作按钮 -->
      <q-card-section class="action-buttons">
        <q-btn
          v-if="!practiceStore.showResult"
          label="提交答案"
          color="primary"
          :disabled="!practiceStore.canSubmit"
          @click="submitAnswer"
        />
        <q-btn
          v-else-if="!practiceStore.isLastQuestion"
          label="下一题"
          color="primary"
          @click="practiceStore.nextQuestion()"
        />
        <q-btn
          v-else
          label="查看结果"
          color="positive"
          @click="finishPractice"
        />
        <q-btn
          label="结束练习"
          flat
          color="grey"
          @click="showEndPracticeDialog = true"
        />
      </q-card-section>
    </q-card>

    <!-- 结束练习对话框 -->
    <q-dialog v-model="showEndPracticeDialog" persistent no-focus>
      <q-card style="width: 300px;">
        <q-card-section>
          <div class="text-center">
            确定要结束练习吗？
          </div>
        </q-card-section>
        <q-card-actions align="center">
          <q-btn @click="showEndPracticeDialog = false" color="grey">取消</q-btn>
          <q-btn @click="confirmEndPractice" color="primary">确认</q-btn>
        </q-card-actions>
      </q-card>
    </q-dialog>
  </q-page>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { usePracticeStore } from 'src/stores/practice-store'

const router = useRouter()
const route = useRoute()
const practiceStore = usePracticeStore()

// 对话框状态
const showEndPracticeDialog = ref(false)

// 方法
const startPractice = async () => {
  try {
    await practiceStore.startPractice()
  } catch (err) {
    console.error('开始练习失败:', err)
    alert('开始练习失败，请稍后重试')
  }
}

const submitAnswer = async () => {
  try {
    await practiceStore.submitAnswer()
  } catch (err) {
    console.error('提交答案失败:', err)
    alert('提交答案失败，请稍后重试')
  }
}

const finishPractice = () => {
  // 跳转到结果页面
  router.push({
    path: '/practice-result',
    query: {
      session_id: practiceStore.sessionId,
      total: practiceStore.questions.length,
      correct: practiceStore.correctCount
    }
  })
  
  practiceStore.endPractice()
}

const confirmEndPractice = () => {
  practiceStore.endPractice()
  showEndPracticeDialog.value = false
  // 设置数据更新标志，通知学习分析报告页面需要重新加载数据
  localStorage.setItem('learning_report_needs_refresh', 'true')
}

// 从路由参数加载练习（收藏夹/错题集练习）
onMounted(() => {
  const sessionIdFromRoute = route.query.session_id
  const questionsFromRoute = route.query.questions

  if (sessionIdFromRoute && questionsFromRoute) {
    try {
      const parsedQuestions = JSON.parse(questionsFromRoute)
      practiceStore.sessionId = parseInt(sessionIdFromRoute)
      practiceStore.questions = parsedQuestions
      practiceStore.currentIndex = 0
      practiceStore.showResult = false
      practiceStore.isCorrect = false
      practiceStore.correctCount = 0
      practiceStore.isPracticing = true

      const firstQuestion = practiceStore.questions[0]
      if (firstQuestion.question_type === 'multiple_choice') {
        practiceStore.currentAnswer = []
      } else {
        practiceStore.currentAnswer = null
      }
    } catch (e) {
      console.error('解析题目数据失败:', e)
    }
  }
})
</script>

<style scoped>
.practice-page {
  padding: 20px;
  padding-bottom: 80px; /* 为底部导航栏留出空间 */
  max-width: 800px;
  margin: 0 auto;
}

.card-shadow {
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.practice-settings {
  max-width: 400px;
  margin: 0 auto;
  padding: 20px;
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
}

.option-item:hover {
  background-color: #e8e8e8;
}

.answer-feedback {
  margin: 20px 0;
  padding: 15px;
  border-radius: 8px;
}

.answer-feedback.correct {
  background-color: #e8f5e8;
  border-left: 4px solid #4caf50;
}

.answer-feedback.wrong {
  background-color: #ffebee;
  border-left: 4px solid #f44336;
}

.feedback-title {
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 10px;
}

.answer-feedback.correct .feedback-title {
  color: #4caf50;
}

.answer-feedback.wrong .feedback-title {
  color: #f44336;
}

.correct-answer {
  font-size: 16px;
  margin-bottom: 10px;
  color: #333;
}

.explanation {
  line-height: 1.6;
  color: #666;
}

.action-buttons {
  display: flex;
  gap: 15px;
  justify-content: center;
  padding-top: 20px;
  border-top: 1px solid #eee;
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
