<template>
  <q-page class="practice-result-page">
    <q-card class="card-shadow">
      <q-banner>
        <div class="text-h4">练习结果</div>
      </q-banner>

      <q-card-section>
        <!-- 成绩统计 -->
        <div class="result-stats">
          <div class="stat-item">
            <div class="stat-value">{{ totalQuestions }}</div>
            <div class="stat-label">总题数</div>
          </div>
          <div class="stat-item">
            <div class="stat-value correct">{{ correctCount }}</div>
            <div class="stat-label">答对</div>
          </div>
          <div class="stat-item">
            <div class="stat-value wrong">{{ wrongCount }}</div>
            <div class="stat-label">答错</div>
          </div>
          <div class="stat-item">
            <div class="stat-value" :class="getRateClass">{{ correctRate }}%</div>
            <div class="stat-label">正确率</div>
          </div>
        </div>

        <!-- 评价 -->
        <div class="result-evaluation" :class="getEvaluationClass">
          {{ evaluationText }}
        </div>

        <!-- 操作按钮 -->
        <div class="action-buttons">
          <q-btn
            label="继续练习"
            color="primary"
            @click="continuePractice"
          />
          <q-btn
            label="查看错题"
            color="warning"
            to="/wrong-questions"
          />
          <q-btn
            label="返回首页"
            flat
            to="/"
          />
        </div>
      </q-card-section>
    </q-card>
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()

// 响应式数据
const totalQuestions = ref(0)
const correctCount = ref(0)

// 计算属性
const wrongCount = computed(() => {
  return totalQuestions.value - correctCount.value
})

const correctRate = computed(() => {
  if (totalQuestions.value === 0) return 0
  return Math.round((correctCount.value / totalQuestions.value) * 100)
})

const getRateClass = computed(() => {
  if (correctRate.value >= 80) return 'excellent'
  if (correctRate.value >= 60) return 'good'
  return 'poor'
})

const evaluationText = computed(() => {
  if (correctRate.value >= 90) return '🎉 太棒了！继续保持！'
  if (correctRate.value >= 80) return '👍 做得很好！'
  if (correctRate.value >= 60) return '💪 还需努力！'
  return '📚 多加练习，你会进步的！'
})

const getEvaluationClass = computed(() => {
  if (correctRate.value >= 80) return 'excellent'
  if (correctRate.value >= 60) return 'good'
  return 'poor'
})

// 方法
const continuePractice = () => {
  router.push('/practice')
}

// 生命周期
onMounted(() => {
  // 从路由参数获取结果
  totalQuestions.value = parseInt(route.query.total) || 0
  correctCount.value = parseInt(route.query.correct) || 0
})
</script>

<style scoped>
.practice-result-page {
  padding: 20px;
  max-width: 600px;
  margin: 0 auto;
}

.card-shadow {
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.result-stats {
  display: flex;
  justify-content: space-around;
  margin: 30px 0;
  padding: 20px;
  background-color: #f9f9f9;
  border-radius: 12px;
}

.stat-item {
  text-align: center;
}

.stat-value {
  font-size: 36px;
  font-weight: 700;
  color: #333;
  margin-bottom: 5px;
}

.stat-value.correct {
  color: #4caf50;
}

.stat-value.wrong {
  color: #f44336;
}

.stat-value.excellent {
  color: #4caf50;
}

.stat-value.good {
  color: #ff9800;
}

.stat-value.poor {
  color: #f44336;
}

.stat-label {
  font-size: 14px;
  color: #666;
}

.result-evaluation {
  text-align: center;
  font-size: 20px;
  font-weight: 600;
  padding: 20px;
  margin: 20px 0;
  border-radius: 8px;
}

.result-evaluation.excellent {
  background-color: #e8f5e8;
  color: #4caf50;
}

.result-evaluation.good {
  background-color: #fff3e0;
  color: #ff9800;
}

.result-evaluation.poor {
  background-color: #ffebee;
  color: #f44336;
}

.action-buttons {
  display: flex;
  gap: 15px;
  justify-content: center;
  margin-top: 30px;
}

@media (max-width: 768px) {
  .result-stats {
    flex-wrap: wrap;
    gap: 20px;
  }
  
  .stat-item {
    flex: 1;
    min-width: 80px;
  }
  
  .action-buttons {
    flex-direction: column;
  }
  
  .action-buttons .q-btn {
    width: 100%;
  }
}
</style>
