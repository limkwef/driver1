<template>
  <q-page class="question-detail-page">
    <q-card class="card-shadow">
      <q-banner>
        <div class="text-h4">题目详情</div>
      </q-banner>

      <q-card-section>
        <div v-if="loading" class="flex justify-center py-10">
          <q-spinner size="40px" color="primary" />
        </div>
        <div v-else-if="error" class="text-red-500 text-center py-10">
          {{ error }}
          <q-btn label="返回" to="/questions" class="mt-4" />
        </div>
        <div v-else-if="!question" class="text-gray-500 text-center py-10">
          题目不存在
          <q-btn label="返回" to="/questions" class="mt-4" />
        </div>
        <div v-else>
          <!-- 题目头部信息 -->
          <div class="question-header">
            <div class="question-type-tag" :class="getQuestionTypeClass(question.question_type)">
              {{ getQuestionTypeText(question.question_type) }}
            </div>
            <div class="question-difficulty" :class="getDifficultyClass(question.difficulty)">
              {{ getDifficultyText(question.difficulty) }}
            </div>
          </div>

          <!-- 题目内容 -->
          <div class="question-content">
            {{ question.content }}
          </div>

          <!-- 选项 -->
          <div class="question-options">
            <div
              v-for="(option, key) in question.options"
              :key="key"
              class="option-item"
            >
              <span class="option-label">{{ key }}</span>
              <span class="option-content">{{ option }}</span>
            </div>
          </div>

          <!-- 正确答案 -->
          <div class="question-answer">
            <div class="answer-label">正确答案：</div>
            <div class="answer-content">{{ formatAnswer(question.correct_answer) }}</div>
          </div>

          <!-- 答案解析 -->
          <div class="question-explanation">
            <div class="explanation-label">答案解析：</div>
            <div class="explanation-content">{{ question.explanation || '暂无解析' }}</div>
          </div>

          <!-- 题目信息 -->
          <div class="question-info">
            <div class="info-item">
              <span class="info-label">章节：</span>
              <span class="info-value">{{ question.chapter || '未分类' }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">练习次数：</span>
              <span class="info-value">{{ question.practice_count }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">正确率：</span>
              <span class="info-value">{{ question.correct_rate }}%</span>
            </div>
          </div>

          <!-- 操作按钮 -->
          <div class="action-buttons">
            <q-btn label="返回列表" to="/questions" />
            <q-btn
              :label="isFavorited ? '取消收藏' : '收藏题目'"
              :color="isFavorited ? 'negative' : 'secondary'"
              :icon="isFavorited ? 'star' : 'star_border'"
              :loading="favoriteLoading"
              @click="toggleFavorite"
            />
          </div>
        </div>
      </q-card-section>
    </q-card>
  </q-page>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import axios from 'axios'
import { useQuasar } from 'quasar'

const route = useRoute()
const $q = useQuasar()

const question = ref(null)
const loading = ref(false)
const error = ref(null)
const isFavorited = ref(false)
const favoriteLoading = ref(false)

const fetchQuestion = async () => {
  const questionId = route.params.id
  if (!questionId) return

  loading.value = true
  error.value = null

  try {
    const response = await axios.get(`/questions/${questionId}`)
    question.value = response.data
    checkFavoriteStatus()
  } catch (err) {
    console.error('获取题目详情失败:', err)
    error.value = '获取题目详情失败，请稍后重试'
  } finally {
    loading.value = false
  }
}

const checkFavoriteStatus = async () => {
  if (!question.value) return

  try {
    const response = await axios.get(`/practice/favorites/${question.value.id}/check`)
    isFavorited.value = response.data.is_favorited
  } catch (err) {
    console.error('检查收藏状态失败:', err)
  }
}

const toggleFavorite = async () => {
  if (!question.value) return

  favoriteLoading.value = true

  try {
    if (isFavorited.value) {
      await axios.delete(`/practice/favorites/${question.value.id}`)
      isFavorited.value = false
      $q.notify({
        type: 'positive',
        message: '已取消收藏'
      })
    } else {
      await axios.post('/practice/favorites', {
        question_id: question.value.id
      })
      isFavorited.value = true
      $q.notify({
        type: 'positive',
        message: '收藏成功'
      })
    }
  } catch (err) {
    console.error('操作收藏失败:', err)
    $q.notify({
      type: 'negative',
      message: '操作失败，请稍后重试'
    })
  } finally {
    favoriteLoading.value = false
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

const getDifficultyText = (difficulty) => {
  const difficultyMap = {
    'easy': '简单',
    'medium': '中等',
    'hard': '困难'
  }
  return difficultyMap[difficulty] || difficulty
}

const getDifficultyClass = (difficulty) => {
  const classMap = {
    'easy': 'difficulty-easy',
    'medium': 'difficulty-medium',
    'hard': 'difficulty-hard'
  }
  return classMap[difficulty] || ''
}

const formatAnswer = (answer) => {
  if (!answer) return ''

  // 多选题格式：A,B,C → A、B、C
  if (answer.includes(',')) {
    return answer.split(',').join('、')
  }

  // 判断题格式：true → 正确，false → 错误
  if (answer === 'true') return '正确'
  if (answer === 'false') return '错误'

  return answer
}



// 生命周期
onMounted(() => {
  fetchQuestion()
})
</script>

<style scoped>
.question-detail-page {
  padding: 20px;
  max-width: 800px;
  margin: 0 auto;
}

.card-shadow {
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.question-header {
  display: flex;
  gap: 15px;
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

.question-difficulty {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 15px;
  font-size: 14px;
  font-weight: 500;
}

.difficulty-easy {
  background-color: #e8f5e8;
  color: #4caf50;
}

.difficulty-medium {
  background-color: #fff3e0;
  color: #ff9800;
}

.difficulty-hard {
  background-color: #ffebee;
  color: #f44336;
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

.question-answer {
  margin-bottom: 25px;
  padding: 15px;
  background-color: #e8f5e8;
  border-radius: 8px;
}

.answer-label {
  font-weight: 600;
  margin-bottom: 5px;
  color: #4caf50;
}

.answer-content {
  font-size: 16px;
  font-weight: 500;
}

.question-explanation {
  margin-bottom: 25px;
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

.question-info {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
  margin-bottom: 25px;
  padding: 15px;
  background-color: #f5f5f5;
  border-radius: 8px;
}

.info-item {
  display: flex;
  align-items: center;
  gap: 5px;
}

.info-label {
  font-weight: 500;
  color: #666;
}

.info-value {
  color: #333;
}

.action-buttons {
  display: flex;
  gap: 15px;
  justify-content: flex-end;
  margin-top: 20px;
}

@media (max-width: 768px) {
  .question-info {
    flex-direction: column;
    align-items: flex-start;
  }

  .action-buttons {
    flex-direction: column;
  }

  .action-buttons .q-btn {
    width: 100%;
  }
}
</style>
