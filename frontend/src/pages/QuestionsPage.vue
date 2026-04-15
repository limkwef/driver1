<template>
  <q-page class="questions-page">
    <q-card class="card-shadow">
      <q-banner>
        <div class="text-h4">题库</div>
      </q-banner>

      <!-- 搜索框 -->
      <q-card-section>
        <div class="search-section">
          <q-input
            v-model="searchKeyword"
            placeholder="搜索题目内容..."
            outlined
            dense
            clearable
            @clear="handleSearchClear"
            @keyup.enter="handleSearch"
          >
            <template v-slot:prepend>
              <q-icon name="search" />
            </template>
            <template v-slot:append>
              <q-btn
                flat
                round
                dense
                icon="tune"
                @click="showAdvancedFilters = !showAdvancedFilters"
                :color="showAdvancedFilters ? 'primary' : 'grey'"
              />
            </template>
          </q-input>

          <!-- 高级筛选 -->
          <q-slide-transition>
            <div v-show="showAdvancedFilters" class="advanced-filters q-mt-md">
              <div class="row q-col-gutter-md">
                <div class="col-12 col-sm-3">
                  <q-select
                    v-model="filters.subject"
                    label="选择科目"
                    :options="subjectOptions"
                    clearable
                    outlined
                    dense
                  />
                </div>
                <div class="col-12 col-sm-3">
                  <q-select
                    v-model="filters.chapter"
                    label="选择章节"
                    :options="chapterOptions"
                    clearable
                    outlined
                    dense
                  />
                </div>
                <div class="col-12 col-sm-3">
                  <q-select
                    v-model="filters.questionType"
                    label="选择题型"
                    :options="questionTypeOptions"
                    clearable
                    outlined
                    dense
                  />
                </div>
                <div class="col-12 col-sm-3">
                  <q-btn
                    label="搜索"
                    color="primary"
                    class="full-width"
                    @click="handleSearch"
                    :loading="loading"
                  />
                </div>
              </div>
            </div>
          </q-slide-transition>

          <!-- 搜索历史 -->
          <q-slide-transition>
            <div v-show="searchHistory.length > 0 && searchKeyword" class="search-history q-mt-md">
              <div class="row items-center justify-between q-mb-sm">
                <span class="text-caption text-grey">搜索历史</span>
                <q-btn
                  flat
                  dense
                  size="sm"
                  label="清空"
                  color="grey"
                  @click="clearSearchHistory"
                />
              </div>
              <div class="history-items">
                <q-chip
                  v-for="(item, index) in searchHistory"
                  :key="index"
                  clickable
                  outline
                  color="primary"
                  text-color="primary"
                  @click="selectHistoryItem(item)"
                  class="q-mr-sm q-mb-sm"
                >
                  {{ item }}
                </q-chip>
              </div>
            </div>
          </q-slide-transition>
        </div>
      </q-card-section>

      <!-- 统计信息 -->
      <q-card-section v-if="!loading">
        <div class="stats-info">
          <q-icon name="assessment" class="stats-icon" />
          <span v-if="isSearching">
            找到 <strong>{{ total }}</strong> 条符合的题目
          </span>
          <span v-else>
            题库共有 <strong>{{ total }}</strong> 道题目
          </span>
        </div>
      </q-card-section>

      <!-- 题目列表 -->
      <q-card-section>
        <div v-if="loading" class="flex justify-center py-10">
          <q-spinner size="40px" color="primary" />
        </div>
        <div v-else-if="error" class="text-red-500 text-center py-10">
          {{ error }}
        </div>
        <div v-else-if="questions.length === 0" class="text-gray-500 text-center py-10">
          暂无题目
        </div>
        <q-list v-else>
          <q-item
            v-for="question in questions"
            :key="question.id"
            clickable
            class="question-item"
            @click="showQuestionDetail(question)"
          >
            <q-item-section>
              <div class="question-type-tag" :class="getQuestionTypeClass(question.question_type)">
                {{ getQuestionTypeText(question.question_type) }}
              </div>
              <div class="question-content" v-html="highlightKeyword(question.content)"></div>
              <div class="question-info">
                <span class="chapter">{{ question.chapter }}</span>
                <span class="difficulty" :class="getDifficultyClass(question.difficulty)">
                  {{ getDifficultyText(question.difficulty) }}
                </span>
              </div>
            </q-item-section>
            <q-item-section side>
              <q-icon name="chevron_right" />
            </q-item-section>
          </q-item>
        </q-list>
      </q-card-section>

      <!-- 分页 -->
      <q-card-section v-if="!loading && questions.length > 0">
        <q-pagination
          v-model="page"
          :max="totalPages"
          :first="1"
          :last="totalPages"
          @update:model-value="handlePageChange"
          class="flex justify-center"
        />
      </q-card-section>
    </q-card>

    <!-- 题目详情对话框 -->
    <q-dialog v-model="showDetailDialog" maximized no-focus>
      <q-card>
        <q-card-section class="row items-center bg-primary text-white">
          <div class="text-h6">题目详情</div>
          <q-space />
          <q-btn icon="close" flat round dense v-close-popup />
        </q-card-section>

        <q-card-section v-if="selectedQuestion" class="q-pa-md">
          <!-- 题目头部信息 -->
          <div class="question-header">
            <div class="question-type-tag" :class="getQuestionTypeClass(selectedQuestion.question_type)">
              {{ getQuestionTypeText(selectedQuestion.question_type) }}
            </div>
            <div class="question-difficulty" :class="getDifficultyClass(selectedQuestion.difficulty)">
              {{ getDifficultyText(selectedQuestion.difficulty) }}
            </div>
            <div class="question-subject">
              {{ getSubjectText(selectedQuestion.subject) }}
            </div>
          </div>

          <!-- 题目内容 -->
          <div class="question-content-box">
            {{ selectedQuestion.content }}
          </div>

          <!-- 选项 -->
          <div class="options-section">
            <div
              v-for="(option, key) in selectedQuestion.options"
              :key="key"
              class="option-item"
              :class="{ 'correct-option': key === selectedQuestion.correct_answer }"
            >
              <span class="option-label">{{ key }}</span>
              <span class="option-content">{{ option }}</span>
            </div>
          </div>

          <!-- 正确答案 -->
          <div class="answer-section">
            <div class="answer-label">正确答案</div>
            <div class="answer-value">{{ formatAnswer(selectedQuestion.correct_answer) }}</div>
          </div>

          <!-- 答案解析 -->
          <div class="explanation-section">
            <div class="explanation-label">答案解析</div>
            <div class="explanation-content">{{ selectedQuestion.explanation || '暂无解析' }}</div>
          </div>

          <!-- 题目统计 -->
          <div class="stats-section">
            <div class="stat-item">
              <q-icon name="visibility" />
              <span>练习次数：{{ selectedQuestion.practice_count }}</span>
            </div>
            <div class="stat-item">
              <q-icon name="trending_up" />
              <span>正确率：{{ selectedQuestion.correct_rate }}%</span>
            </div>
          </div>

          <!-- 章节信息 -->
          <div class="chapter-info">
            <q-icon name="bookmark" />
            <span>{{ selectedQuestion.chapter || '未分类' }}</span>
          </div>
        </q-card-section>

        <q-card-actions align="right" class="q-pa-md">
          <q-btn flat label="关闭" color="grey" v-close-popup />
          <q-btn
            :label="isFavorited ? '取消收藏' : '收藏题目'"
            :color="isFavorited ? 'negative' : 'secondary'"
            :icon="isFavorited ? 'star' : 'star_border'"
            :loading="favoriteLoading"
            @click="toggleFavorite"
          />
          <q-btn
            label="AI解析"
            color="primary"
            icon="psychology"
            :loading="aiLoading"
            @click="analyzeWithAI"
          />
        </q-card-actions>

        <!-- AI解析结果对话框 -->
        <q-dialog v-model="showAIResultDialog" no-focus>
          <q-card style="width: 90vw; max-width: 600px;">
            <q-card-section class="row items-center bg-primary text-white">
              <div class="text-h6">AI题目解析</div>
              <q-space />
              <q-btn icon="close" flat round dense v-close-popup />
            </q-card-section>
            <q-card-section v-if="aiAnalysisResult">
              <div class="ai-analysis-content">
                {{ aiAnalysisResult }}
              </div>
            </q-card-section>
            <q-card-section v-else-if="aiLoading">
              <div class="flex justify-center items-center">
                <q-spinner size="40px" color="primary" />
                <span class="q-ml-4">AI正在解析题目...</span>
              </div>
            </q-card-section>
            <q-card-actions align="right">
              <q-btn label="关闭" color="grey" v-close-popup />
            </q-card-actions>
          </q-card>
        </q-dialog>
      </q-card>
    </q-dialog>
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import axios from 'axios'
import { useQuasar } from 'quasar'

const $q = useQuasar()

const questions = ref([])
const loading = ref(false)
const error = ref(null)
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)

const showDetailDialog = ref(false)
const selectedQuestion = ref(null)
const isFavorited = ref(false)
const favoriteLoading = ref(false)

// AI解析相关
const aiLoading = ref(false)
const showAIResultDialog = ref(false)
const aiAnalysisResult = ref(null)

const searchKeyword = ref('')
const showAdvancedFilters = ref(false)
const isSearching = ref(false)
const searchHistory = ref([])

const filters = ref({
  subject: null,
  chapter: null,
  questionType: null
})

const loadFilters = () => {
  const savedFilters = localStorage.getItem('questionFilters')
  if (savedFilters) {
    filters.value = JSON.parse(savedFilters)
  }
}

const saveFilters = () => {
  localStorage.setItem('questionFilters', JSON.stringify(filters.value))
}

const loadSearchHistory = () => {
  const history = localStorage.getItem('searchHistory')
  if (history) {
    searchHistory.value = JSON.parse(history)
  }
}

const saveSearchHistory = (keyword) => {
  if (!keyword || !keyword.trim()) return
  
  const trimmedKeyword = keyword.trim()
  
  // 移除重复项
  searchHistory.value = searchHistory.value.filter(item => item !== trimmedKeyword)
  
  // 添加到开头
  searchHistory.value.unshift(trimmedKeyword)
  
  // 限制历史记录数量（最多10条）
  if (searchHistory.value.length > 10) {
    searchHistory.value = searchHistory.value.slice(0, 10)
  }
  
  // 保存到本地存储
  localStorage.setItem('searchHistory', JSON.stringify(searchHistory.value))
}

const clearSearchHistory = () => {
  searchHistory.value = []
  localStorage.removeItem('searchHistory')
}

const subjectOptions = [
  { label: '科目一', value: 'subject1' },
  { label: '科目四', value: 'subject4' }
]

const questionTypeOptions = [
  { label: '单选题', value: 'single_choice' },
  { label: '多选题', value: 'multiple_choice' },
  { label: '判断题', value: 'judgment' }
]

const chapterOptions = ref([])

const totalPages = computed(() => {
  return Math.ceil(total.value / pageSize.value)
})

// 监听科目变化，重新获取章节
watch(() => filters.value.subject, (newSubject) => {
  // 当科目改变时，清空章节选择
  filters.value.chapter = null
  // 重新获取章节列表
  fetchChapters(newSubject)
})

const fetchChapters = async (subject = null) => {
  try {
    const params = {}
    if (subject) {
      params.subject = subject.value
    }
    const response = await axios.get('/questions/chapters', { params })
    chapterOptions.value = response.data.map(chapter => ({
      label: chapter,
      value: chapter
    }))
  } catch (err) {
    console.error('获取章节失败:', err)
  }
}

const fetchQuestions = async () => {
  loading.value = true
  error.value = null
  isSearching.value = false

  try {
    const params = {
      page: page.value,
      page_size: pageSize.value
    }

    if (filters.value.subject) params.subject = filters.value.subject.value
    if (filters.value.chapter) params.chapter = filters.value.chapter.value
    if (filters.value.questionType) params.question_type = filters.value.questionType.value

    const response = await axios.get('/questions', { params })
    questions.value = response.data.items
    total.value = response.data.total
  } catch (err) {
    console.error('获取题目失败:', err)
    error.value = '获取题目失败，请稍后重试'
  } finally {
    loading.value = false
  }
}

const handleSearch = async () => {
  // 保存筛选状态
  saveFilters()

  // 保存搜索历史
  if (searchKeyword.value.trim()) {
    saveSearchHistory(searchKeyword.value)
  }

  loading.value = true
  error.value = null
  isSearching.value = true

  try {
    const params = {
      page: 1,
      page_size: pageSize.value
    }

    if (searchKeyword.value.trim()) {
      params.keyword = searchKeyword.value.trim()
    }
    if (filters.value.subject) params.subject = filters.value.subject.value
    if (filters.value.chapter) params.chapter = filters.value.chapter.value
    if (filters.value.questionType) params.question_type = filters.value.questionType.value

    const response = await axios.get('/questions/search', { params })
    questions.value = response.data.questions
    total.value = response.data.total
    page.value = 1
  } catch (err) {
    console.error('搜索题目失败:', err)
    error.value = '搜索失败，请稍后重试'
  } finally {
    loading.value = false
  }
}

const selectHistoryItem = (keyword) => {
  searchKeyword.value = keyword
  handleSearch()
}

const handleSearchClear = () => {
  searchKeyword.value = ''
  isSearching.value = false
  page.value = 1
  fetchQuestions()
}

const highlightKeyword = (text) => {
  if (!searchKeyword.value || !text) return text
  const keyword = searchKeyword.value.trim()
  if (!keyword) return text

  const regex = new RegExp(`(${keyword})`, 'gi')
  return text.replace(regex, '<mark>$1</mark>')
}

const showQuestionDetail = async (question) => {
  selectedQuestion.value = question
  showDetailDialog.value = true
  await checkFavoriteStatus()
}

const checkFavoriteStatus = async () => {
  if (!selectedQuestion.value) return

  try {
    const response = await axios.get(`/practice/favorites/${selectedQuestion.value.id}/check`)
    isFavorited.value = response.data.is_favorited
  } catch (err) {
    console.error('检查收藏状态失败:', err)
  }
}

const toggleFavorite = async () => {
  if (!selectedQuestion.value) return

  favoriteLoading.value = true

  try {
    if (isFavorited.value) {
      await axios.delete(`/practice/favorites/${selectedQuestion.value.id}`)
      isFavorited.value = false
      $q.notify({
        type: 'positive',
        message: '已取消收藏'
      })
    } else {
      await axios.post('/practice/favorites', {
        question_id: selectedQuestion.value.id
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

const analyzeWithAI = async () => {
  if (!selectedQuestion.value) return

  aiLoading.value = true
  showAIResultDialog.value = true
  aiAnalysisResult.value = null

  try {
    const response = await axios.post('/ai/analyze-question', {
      question_id: selectedQuestion.value.id
    })
    aiAnalysisResult.value = response.data.analysis
  } catch (err) {
    console.error('AI解析失败:', err)
    $q.notify({
      type: 'negative',
      message: 'AI解析失败，请稍后重试'
    })
  } finally {
    aiLoading.value = false
  }
}

const handlePageChange = (newPage) => {
  page.value = newPage
  fetchQuestions()
}

const getQuestionTypeText = (type) => {
  const typeMap = {
    'single_choice': '单选',
    'multiple_choice': '多选',
    'judgment': '判断'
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

const getSubjectText = (subject) => {
  const subjectMap = {
    'subject1': '科目一',
    'subject4': '科目四'
  }
  return subjectMap[subject] || subject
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

onMounted(async () => {
  loadSearchHistory()
  loadFilters()
  await fetchChapters()
  await fetchQuestions()
})
</script>

<style scoped>
.questions-page {
  padding: 20px;
  padding-bottom: 80px; /* 为底部导航栏留出空间 */
  max-width: 1000px;
  margin: 0 auto;
}

.card-shadow {
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.search-section {
  margin-bottom: 20px;
}

.stats-info {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 16px;
  background-color: #e3f2fd;
  border-radius: 8px;
  font-size: 14px;
  color: #1976d2;
  margin-bottom: 15px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.stats-icon {
  font-size: 20px;
  color: #1976d2;
}

.stats-info strong {
  font-size: 18px;
  font-weight: 600;
  color: #1976d2;
}

.advanced-filters {
  background-color: #f5f5f5;
  padding: 15px;
  border-radius: 8px;
  margin-top: 10px;
}

.search-history {
  background-color: #fafafa;
  padding: 10px;
  border-radius: 8px;
  margin-top: 10px;
}

.history-items {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.filter-section {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 20px;
}

.question-item {
  border-bottom: 1px solid #f0f0f0;
  padding: 20px;
  transition: all 0.3s ease;
  border-radius: 8px;
  margin-bottom: 10px;
  background: var(--white);
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.question-item:hover {
  background-color: #f8f9fa;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.question-type-tag {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 16px;
  font-size: 12px;
  font-weight: 600;
  margin-right: 12px;
  color: white;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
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

.question-type-tag:hover {
  transform: scale(1.05);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
}

.question-content {
  margin: 10px 0;
  line-height: 1.5;
}

.question-content :deep(mark) {
  background-color: #fff3cd;
  padding: 2px 4px;
  border-radius: 3px;
  font-weight: 500;
}

.question-info {
  display: flex;
  gap: 20px;
  font-size: 14px;
  color: #666;
  margin-top: 10px;
}

.difficulty {
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 12px;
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

.filter-section {
  margin-bottom: 20px;
}

.question-header {
  display: flex;
  gap: 15px;
  align-items: center;
  margin-bottom: 20px;
}

.question-difficulty {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 12px;
  font-weight: 500;
}

.question-subject {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 12px;
  background-color: #e3f2fd;
  color: #1976d2;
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
  padding: 16px 20px;
  margin-bottom: 12px;
  background-color: #f5f5f5;
  border-radius: 8px;
  transition: all 0.3s ease;
  cursor: pointer;
  border: 2px solid transparent;
}

.option-item:hover {
  background-color: #e8e8e8;
  transform: translateX(5px);
  border-color: rgba(25, 118, 210, 0.2);
}

.correct-option {
  background-color: #e8f5e8;
  border-left: 4px solid #4caf50;
  border-color: #4caf50;
  box-shadow: 0 2px 8px rgba(76, 175, 80, 0.2);
}

.incorrect-option {
  background-color: #ffebee;
  border-left: 4px solid #f44336;
  border-color: #f44336;
  box-shadow: 0 2px 8px rgba(244, 67, 54, 0.2);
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

.stats-section {
  display: flex;
  gap: 30px;
  margin-bottom: 20px;
  padding: 15px;
  background-color: #f5f5f5;
  border-radius: 8px;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #666;
}

.chapter-info {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 15px;
  background-color: #e3f2fd;
  border-radius: 8px;
  color: #1976d2;
}

.ai-analysis-content {
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-word;
}

@media (max-width: 768px) {
  .questions-page {
    padding: 10px;
  }

  .question-header {
    flex-wrap: wrap;
  }

  .stats-section {
    flex-direction: column;
    gap: 15px;
  }
}
</style>
