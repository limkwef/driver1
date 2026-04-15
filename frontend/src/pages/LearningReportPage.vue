<template>
  <div class="learning-report-page">
    <q-card class="q-mb-4">
      <q-banner>
        <div class="flex justify-between items-center w-full">
          <div>
            <div class="text-h5">学习分析报告</div>
            <div class="text-caption text-grey">基于您的练习和考试数据生成</div>
          </div>
          <div v-if="updateTimes[activeTab]" class="text-caption text-grey">
            更新时间: {{ updateTimes[activeTab] }}
          </div>
        </div>
      </q-banner>
      <q-card-section>
        <div class="flex justify-between items-center q-mb-4">
          <q-tabs v-model="activeTab">
            <q-tab name="subject1" label="科目一" />
            <q-tab name="subject4" label="科目四" />
          </q-tabs>
          <q-btn
            label="刷新数据"
            color="primary"
            icon="refresh"
            :loading="loading"
            @click="refreshData"
          />
        </div>

        <div v-if="loading" class="q-my-8">
          <!-- 骨架屏 - 更贴近真实内容 -->
          <div class="q-mb-4">
            <div class="skeleton h-12 q-mb-2"></div>
            <div class="skeleton h-8 q-mb-2"></div>
          </div>
          
          <!-- 章节分析骨架屏 -->
          <div class="q-mb-4">
            <div class="skeleton h-12 q-mb-4"></div>
            <div class="skeleton h-40 q-mb-4"></div>
            <div class="overflow-x-auto">
              <div class="skeleton h-8 q-mb-2 w-full"></div>
              <div class="skeleton h-6 q-mb-2 w-full"></div>
              <div class="skeleton h-6 q-mb-2 w-full"></div>
              <div class="skeleton h-6 q-mb-2 w-full"></div>
            </div>
          </div>
          
          <!-- 薄弱点分析骨架屏 -->
          <div class="q-mb-4">
            <div class="skeleton h-12 q-mb-4"></div>
            <div class="skeleton h-24"></div>
          </div>
          
          <!-- AI建议骨架屏 -->
          <div class="q-mb-4">
            <div class="skeleton h-12 q-mb-4"></div>
            <div class="skeleton h-32"></div>
          </div>
          
          <!-- 推荐重点骨架屏 -->
          <div class="q-mb-4">
            <div class="skeleton h-12 q-mb-4"></div>
            <div class="grid grid-cols-1 md:grid-cols-2 gap-2">
              <div class="skeleton h-16"></div>
              <div class="skeleton h-16"></div>
              <div class="skeleton h-16"></div>
              <div class="skeleton h-16"></div>
            </div>
          </div>
          
          <!-- 学习计划骨架屏 -->
          <div class="q-mb-4">
            <div class="skeleton h-12 q-mb-4"></div>
            <div class="skeleton h-40"></div>
          </div>
          
          <!-- 加载状态 -->
          <div class="text-center q-mt-6">
            <q-spinner size="32px" color="primary" />
            <div class="text-caption q-mt-2">正在分析您的学习数据...</div>
          </div>
        </div>

        <div v-else-if="error" class="text-center q-my-8 text-red">
          <q-icon name="error" size="48px" />
          <div class="text-caption q-mt-2">{{ error }}</div>
          <q-btn @click="analyzeWeaknesses" color="primary" class="q-mt-4">
            重新分析
          </q-btn>
        </div>

        <div v-else>
          <!-- 章节正确率分析按钮 -->
          <div class="q-mb-4">
            <q-btn 
              @click="showChapterAnalysis = !showChapterAnalysis" 
              color="primary" 
              outline
              class="full-width"
              :loading="loading"
            >
              <q-icon name="bar_chart" class="q-mr-2" />
              1. 章节正确率分析
            </q-btn>
            
            <div v-if="showChapterAnalysis" class="q-mt-4" style="animation: slideDown 0.3s ease-out;">
              <!-- 图表展示 -->
              <div id="chapterChart" style="width: 100%; height: 400px;" class="q-mb-4"></div>
              <!-- 表格展示 -->
              <div class="overflow-x-auto">
                <table class="w-full text-left border-collapse">
                  <thead>
                    <tr class="bg-gray-100">
                      <th class="p-3 border">章节</th>
                      <th class="p-3 border">正确率</th>
                      <th class="p-3 border">总题数</th>
                      <th class="p-3 border">正确题数</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="(chapter, index) in analysisData[activeTab].chapter_analysis" :key="index" :class="index % 2 === 0 ? 'bg-white' : 'bg-gray-50'">
                      <td class="p-3 border">{{ chapter.chapter }}</td>
                      <td class="p-3 border" :class="chapter.correct_rate < 60 ? 'text-red-600 font-medium' : 'text-green-600 font-medium'">
                        {{ chapter.correct_rate }}%
                      </td>
                      <td class="p-3 border">{{ chapter.total_questions }}</td>
                      <td class="p-3 border">{{ chapter.correct_questions }}</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>
          
          <!-- AI薄弱点分析按钮 -->
          <div class="q-mb-4">
            <q-btn 
              @click="showWeaknessAnalysis = !showWeaknessAnalysis" 
              color="primary" 
              outline
              class="full-width"
              :loading="loading"
            >
              <q-icon name="warning" class="q-mr-2" />
              2. AI薄弱点分析
            </q-btn>
            
            <div v-if="showWeaknessAnalysis" class="q-mt-4" style="animation: slideDown 0.3s ease-out;">
              <div v-if="analysisData[activeTab].weak_chapters.length > 0">
                <q-card class="bg-blue-50 border-l-4 border-blue-400 q-mb-2">
                  <q-card-section>
                    <div class="text-blue-600 font-medium">薄弱章节</div>
                    <div class="q-mt-2">
                      <div v-for="(chapter, index) in analysisData[activeTab].weak_chapters" :key="index" class="q-mb-1">
                        <span class="text-blue-600 mr-2">•</span>
                        {{ chapter }}
                      </div>
                    </div>
                  </q-card-section>
                </q-card>
              </div>
              <div v-else>
                <q-card class="bg-blue-50 border-l-4 border-blue-400 q-mb-2">
                  <q-card-section>
                    <div class="text-blue-600 font-medium">暂无明显薄弱章节</div>
                    <div class="text-caption q-mt-2">继续保持良好的学习状态</div>
                  </q-card-section>
                </q-card>
              </div>
            </div>
          </div>
          
          <!-- AI学习建议按钮 -->
          <div class="q-mb-4">
            <q-btn 
              @click="showAISuggestions = !showAISuggestions" 
              color="primary" 
              outline
              class="full-width"
              :loading="loading"
            >
              <q-icon name="psychology" class="q-mr-2" />
              3. AI学习建议
            </q-btn>
            
            <div v-if="showAISuggestions" class="q-mt-4" style="animation: slideDown 0.3s ease-out;">
              <q-card class="bg-blue-50 border-l-4 border-blue-400">
                <q-card-section>
                  <pre class="whitespace-pre-wrap">{{ analysisData[activeTab].ai_report }}</pre>
                </q-card-section>
              </q-card>
            </div>
          </div>
          
          <!-- 推荐学习重点按钮 -->
          <div class="q-mb-4">
            <q-btn 
              @click="showRecommendedFocus = !showRecommendedFocus" 
              color="primary" 
              outline
              class="full-width"
              :loading="loading"
            >
              <q-icon name="star" class="q-mr-2" />
              4. 推荐学习重点
            </q-btn>
            
            <div v-if="showRecommendedFocus" class="q-mt-4" style="animation: slideDown 0.3s ease-out;">
              <div class="grid grid-cols-1 md:grid-cols-2 gap-2">
                <div v-for="(focus, index) in analysisData[activeTab].recommended_focus" :key="index">
                  <q-card class="bg-blue-50 border-l-4 border-blue-400">
                    <q-card-section>
                      <q-icon name="star" color="primary" class="q-mr-2" />
                      {{ focus }}
                    </q-card-section>
                  </q-card>
                </div>
              </div>
            </div>
          </div>
          
          <!-- 学习计划生成按钮 -->
          <div class="q-mb-4">
            <q-btn 
              @click="generateStudyPlan" 
              color="primary" 
              outline
              class="full-width"
              :loading="planLoading"
            >
              <q-icon name="event_note" class="q-mr-2" />
              5. 生成学习计划
            </q-btn>
            
            <div v-if="studyPlan" class="q-mt-4" style="animation: slideDown 0.3s ease-out;">
              <q-card class="bg-blue-50 border-l-4 border-blue-400">
                <q-card-section>
                  <div class="text-blue-600 font-medium q-mb-2">个性化学习计划</div>
                  <div v-for="(day, index) in studyPlan" :key="index" class="q-mb-3">
                    <div class="font-medium">{{ day.day }}：{{ day.title }}</div>
                    <div class="text-sm q-ml-4 q-mt-1">
                      <div v-for="(task, taskIndex) in day.tasks" :key="taskIndex" class="q-mb-1">
                        • {{ task }}
                      </div>
                    </div>
                  </div>
                </q-card-section>
              </q-card>
            </div>
          </div>
          
          <!-- 获取推荐练习按钮 -->
          <div class="text-center q-mt-6">
            <q-btn 
              @click="getRecommendedQuestions" 
              color="primary" 
              size="lg"
              :loading="recommendLoading"
            >
              <q-icon name="lightbulb" class="q-mr-2" />
              获取推荐练习
            </q-btn>
          </div>
        </div>
      </q-card-section>
    </q-card>

    <!-- 推荐题目对话框 -->
    <q-dialog v-model="recommendDialog" persistent no-focus>
      <q-card style="width: 90vw; max-width: 800px;">
        <q-card-section>
          <div class="text-h5">智能推荐题目</div>
          <div class="text-caption text-grey">基于您的薄弱点生成</div>
        </q-card-section>
        <q-card-section>
          <div v-if="recommendLoading" class="text-center q-my-8">
            <q-spinner size="48px" color="primary" />
            <div class="text-caption q-mt-2">生成推荐题目中...</div>
          </div>
          <div v-else-if="recommendedQuestions.length === 0" class="text-center q-my-8">
            <q-icon name="info" size="48px" color="primary" />
            <div class="text-caption q-mt-2">暂无推荐题目</div>
          </div>
          <div v-else>
            <div class="q-mb-4">
              <div class="text-caption text-grey">共 {{ recommendedQuestions.length }} 道题目</div>
            </div>
            <div v-for="(question, index) in recommendedQuestions" :key="question.question_id" class="q-mb-4">
              <q-card class="border-l-4" :class="{'border-blue-400': question.difficulty === 'easy', 'border-amber-400': question.difficulty === 'medium', 'border-red-400': question.difficulty === 'hard'}">
                <q-card-section>
                  <div class="font-medium q-mb-2">{{ index + 1 }}. {{ question.content }}</div>
                  <div class="text-caption text-grey q-mb-2">
                    {{ question.chapter }} | {{ question.question_type === 'single_choice' ? '单选题' : question.question_type === 'multiple_choice' ? '多选题' : '判断题' }}
                  </div>
                  <q-btn
                    @click="goToQuestion(question.question_id)"
                    color="primary"
                    size="sm"
                    class="q-mt-2"
                  >
                    查看详情
                  </q-btn>
                </q-card-section>
              </q-card>
            </div>
          </div>
        </q-card-section>
        <q-card-actions align="right">
          <q-btn @click="recommendDialog = false" color="primary">关闭</q-btn>
        </q-card-actions>
      </q-card>
    </q-dialog>
  </div>
</template>

<script>
import axios from 'axios'
import * as echarts from 'echarts'
import notificationService from '../services/notification-service'

export default {
  name: 'LearningReportPage',
  data() {
    return {
      activeTab: 'subject1',
      loading: false,
      error: null,
      showChapterAnalysis: false,
      showWeaknessAnalysis: false,
      showAISuggestions: false,
      showRecommendedFocus: false,
      analysisData: {
        subject1: {
          weak_chapters: [],
          chapter_analysis: [],
          ai_report: '',
          recommended_focus: []
        },
        subject4: {
          weak_chapters: [],
          chapter_analysis: [],
          ai_report: '',
          recommended_focus: []
        }
      },
      updateTimes: {
        subject1: null,
        subject4: null
      },
      lastPracticeTime: null,
      lastExamTime: null,
      recommendDialog: false,
      recommendLoading: false,
      recommendedQuestions: [],
      chartInstance: null,
      studyPlan: null,
      planLoading: false
    }
  },
  mounted() {
    // 检查是否需要强制刷新数据
    const needsRefresh = localStorage.getItem('learning_report_needs_refresh') === 'true'
    if (needsRefresh) {
      // 清除标志
      localStorage.removeItem('learning_report_needs_refresh')
      // 强制重新加载数据
      this.lastPracticeTime = null
      this.lastExamTime = null
      // 清除缓存的分析数据
      localStorage.removeItem('learning_report_data_subject1')
      localStorage.removeItem('learning_report_data_subject4')
      localStorage.removeItem('learning_report_update_time_subject1')
      localStorage.removeItem('learning_report_update_time_subject4')
    } else {
      // 尝试从localStorage加载上次保存的时间值
      const savedLastPracticeTime = localStorage.getItem('learning_report_last_practice_time')
      const savedLastExamTime = localStorage.getItem('learning_report_last_exam_time')
      
      if (savedLastPracticeTime && savedLastPracticeTime !== '') {
        this.lastPracticeTime = savedLastPracticeTime
        console.log('从localStorage加载上次练习时间:', savedLastPracticeTime)
      } else {
        this.lastPracticeTime = null
      }
      
      if (savedLastExamTime && savedLastExamTime !== '') {
        this.lastExamTime = savedLastExamTime
        console.log('从localStorage加载上次考试时间:', savedLastExamTime)
      } else {
        this.lastExamTime = null
      }
      
      // 尝试从localStorage加载缓存的分析数据
      try {
        const savedSubject1Data = localStorage.getItem('learning_report_data_subject1')
        const savedSubject4Data = localStorage.getItem('learning_report_data_subject4')
        const savedSubject1UpdateTime = localStorage.getItem('learning_report_update_time_subject1')
        const savedSubject4UpdateTime = localStorage.getItem('learning_report_update_time_subject4')
        
        if (savedSubject1Data) {
          this.analysisData.subject1 = JSON.parse(savedSubject1Data)
          console.log('从localStorage加载科目一缓存数据')
        }
        
        if (savedSubject4Data) {
          this.analysisData.subject4 = JSON.parse(savedSubject4Data)
          console.log('从localStorage加载科目四缓存数据')
        }
        
        if (savedSubject1UpdateTime) {
          this.updateTimes.subject1 = savedSubject1UpdateTime
        }
        
        if (savedSubject4UpdateTime) {
          this.updateTimes.subject4 = savedSubject4UpdateTime
        }
      } catch (error) {
        console.warn('从localStorage加载缓存数据失败:', error)
      }
    }
    
    // 获取用户最后一次练习和考试时间，然后加载数据
    Promise.all([
      this.getLastPracticeTime(),
      this.getLastExamTime()
    ]).then(() => {
      // 页面加载时同时调用AI接口，加载科目一和科目四的分析数据
      this.loadAllSubjectsData()
    }).catch(error => {
      console.error('获取时间失败:', error)
      // 即使获取时间失败，也尝试加载数据
      this.loadAllSubjectsData()
    })
    
    // 监听窗口resize事件，实现图表响应式
    window.addEventListener('resize', this.handleResize)
  },
  beforeUnmount() {
    // 销毁图表实例
    if (this.chartInstance) {
      this.chartInstance.dispose()
      this.chartInstance = null
    }
    // 移除resize事件监听
    window.removeEventListener('resize', this.handleResize)
  },
  watch: {
    activeTab() {
      // 切换科目时重置所有显示状态
      this.showChapterAnalysis = false
      this.showWeaknessAnalysis = false
      this.showAISuggestions = false
      this.showRecommendedFocus = false
      // 切换科目时自动展开第一个模块
      this.showChapterAnalysis = true
      // 使用nextTick确保DOM更新后再初始化图表
      this.$nextTick(() => {
        this.initChart()
      })
    },
    showChapterAnalysis(newVal) {
      // 监听章节分析显示状态变化，展开时初始化图表
      if (newVal) {
        this.$nextTick(() => {
          this.initChart()
        })
      }
    }
  },
  methods: {
    initChart() {
      // 初始化图表
      const chartDom = document.getElementById('chapterChart')
      if (!chartDom) {
        return
      }
      
      // 如果图表实例已存在，先销毁再重新创建
      if (this.chartInstance) {
        this.chartInstance.dispose()
        this.chartInstance = null
      }
      
      this.chartInstance = echarts.init(chartDom)
      this.updateChart()
    },
    
    handleResize() {
      // 窗口大小变化时，自动调整图表大小
      if (this.chartInstance) {
        this.chartInstance.resize()
      }
    },
    
    updateChart() {
      // 更新图表数据
      if (!this.chartInstance || this.analysisData[this.activeTab].chapter_analysis.length === 0) {
        return
      }

      const chapters = this.analysisData[this.activeTab].chapter_analysis.map(item => item.chapter)
      const correctRates = this.analysisData[this.activeTab].chapter_analysis.map(item => item.correct_rate)
      const totalQuestions = this.analysisData[this.activeTab].chapter_analysis.map(item => item.total_questions)

      const option = {
        title: {
          text: '章节正确率统计',
          left: 'center',
          top: 10,
          textStyle: {
            fontSize: 16,
            fontWeight: 'bold',
            color: '#333'
          }
        },
        tooltip: {
          trigger: 'axis',
          axisPointer: {
            type: 'shadow'
          },
          formatter: function(params) {
            const data = params[0]
            const index = params[0].dataIndex
            const rate = data.value
            const total = totalQuestions[index]
            const correct = Math.round((rate / 100) * total)
            const status = rate >= 60 ? '良好' : '需加强'
            return `${data.name}<br/>正确率: ${rate}%<br/>总题数: ${total}题<br/>正确: ${correct}题<br/>状态: ${status}`
          }
        },
        legend: {
          data: ['正确率'],
          bottom: 10,
          itemWidth: 20,
          itemHeight: 12,
          textStyle: {
            fontSize: 12
          }
        },
        grid: {
          left: '3%',
          right: '4%',
          bottom: 80,
          top: 60,
          containLabel: true
        },
        xAxis: {
          type: 'category',
          data: chapters,
          axisLabel: {
            rotate: 0,
            interval: 0,
            fontSize: 10,
            formatter: function(value) {
              // 标签过长时换行显示，每行最多6个字符
              if (value.length > 6) {
                return value.substring(0, 6) + '\n' + value.substring(6, 12)
              }
              return value
            },
            color: '#666'
          },
          axisTick: {
            alignWithLabel: true
          },
          axisLine: {
            lineStyle: {
              color: '#e0e0e0'
            }
          }
        },
        yAxis: {
          type: 'value',
          name: '正确率(%)',
          min: 0,
          max: 100,
          splitLine: {
            show: true,
            lineStyle: {
              type: 'dashed',
              color: '#f0f0f0'
            }
          },
          axisLabel: {
            formatter: '{value}%',
            color: '#666'
          },
          axisLine: {
            show: true,
            lineStyle: {
              color: '#e0e0e0'
            }
          }
        },
        series: [
          {
            name: '正确率',
            type: 'bar',
            data: correctRates,
            barWidth: '50%',
            itemStyle: {
              color: function(params) {
                // 使用渐变色
                if (params.value < 60) {
                  return new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                    { offset: 0, color: '#ff7875' },
                    { offset: 1, color: '#ff4d4f' }
                  ])
                } else if (params.value < 80) {
                  return new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                    { offset: 0, color: '#ffd666' },
                    { offset: 1, color: '#faad14' }
                  ])
                } else {
                  return new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                    { offset: 0, color: '#95de64' },
                    { offset: 1, color: '#52c41a' }
                  ])
                }
              },
              borderRadius: [8, 8, 0, 0]
            },
            label: {
              show: true,
              position: 'top',
              formatter: '{c}%',
              fontSize: 12,
              fontWeight: 'bold',
              color: '#333',
              distance: 8
            },
            emphasis: {
              itemStyle: {
                shadowBlur: 10,
                shadowColor: 'rgba(0, 0, 0, 0.3)'
              }
            },
            markLine: {
              silent: true,
              symbol: 'none',
              data: [
                {
                  yAxis: 60,
                  lineStyle: {
                    color: '#ff9800',
                    type: 'dashed',
                    width: 2
                  },
                  label: {
                    formatter: '及格线 60%',
                    position: 'end',
                    color: '#ff9800',
                    fontSize: 11,
                    fontWeight: 'bold'
                  }
                },
                {
                  yAxis: 80,
                  lineStyle: {
                    color: '#52c41a',
                    type: 'dashed',
                    width: 2
                  },
                  label: {
                    formatter: '优秀线 80%',
                    position: 'end',
                    color: '#52c41a',
                    fontSize: 11,
                    fontWeight: 'bold'
                  }
                }
              ]
            }
          }
        ]
      }

      this.chartInstance.setOption(option)
    },
    
    async analyzeWeaknesses(subject) {
      const targetSubject = subject || this.activeTab
      try {
        const response = await axios.post('/ai/analyze', {
          subject: targetSubject
        })
        this.analysisData[targetSubject] = response.data
        
        // 保存分析数据到localStorage
        try {
          localStorage.setItem(`learning_report_data_${targetSubject}`, JSON.stringify(response.data))
          console.log(`已保存${targetSubject}分析数据到localStorage`)
        } catch (storageError) {
          console.warn(`保存${targetSubject}分析数据到localStorage失败:`, storageError)
        }
        
        // 设置更新时间
        const now = new Date()
        this.updateTimes[targetSubject] = now.toLocaleString('zh-CN', {
          year: 'numeric',
          month: '2-digit',
          day: '2-digit',
          hour: '2-digit',
          minute: '2-digit',
          second: '2-digit'
        })
        
        // 保存更新时间到localStorage
        try {
          localStorage.setItem(`learning_report_update_time_${targetSubject}`, this.updateTimes[targetSubject])
        } catch (storageError) {
          console.warn(`保存${targetSubject}更新时间到localStorage失败:`, storageError)
        }
        
        // 如果是当前选中的科目，自动展开第一个模块并初始化图表
        if (targetSubject === this.activeTab) {
          this.showChapterAnalysis = true
          // 使用nextTick确保DOM更新后再初始化图表
          this.$nextTick(() => {
            this.initChart()
          })
        }
        return true
      } catch (error) {
        console.error(`分析${targetSubject === 'subject1' ? '科目一' : '科目四'}薄弱点失败:`, error)
        const errorMessage = `${targetSubject === 'subject1' ? '科目一' : '科目四'}分析失败，请稍后重试`
        this.error = errorMessage
        notificationService.error(errorMessage)
        return false
      }
    },

    async getLastPracticeTime() {
      try {
        const response = await axios.get('/practice/last-practice-time')
        this.lastPracticeTime = response.data.last_practice_time
        
        // 保存到localStorage（即使为null也保存为空字符串）
        const timeToStore = this.lastPracticeTime || ''
        localStorage.setItem('learning_report_last_practice_time', timeToStore)
        
        return this.lastPracticeTime
      } catch (error) {
        console.error('获取最后一次练习时间失败:', error)
        this.lastPracticeTime = null
        // 保存空字符串到localStorage
        localStorage.setItem('learning_report_last_practice_time', '')
        return null
      }
    },

    async getLastExamTime() {
      try {
        const response = await axios.get('/practice/last-exam-time')
        this.lastExamTime = response.data.last_exam_time
        
        // 保存到localStorage（即使为null也保存为空字符串）
        const timeToStore = this.lastExamTime || ''
        localStorage.setItem('learning_report_last_exam_time', timeToStore)
        
        return this.lastExamTime
      } catch (error) {
        console.error('获取最后一次考试时间失败:', error)
        this.lastExamTime = null
        // 保存空字符串到localStorage
        localStorage.setItem('learning_report_last_exam_time', '')
        return null
      }
    },

    async loadAllSubjectsData() {
      this.loading = true
      this.error = null
      try {
        // 检查是否需要重新加载数据
        const shouldReload = await this.shouldReloadData()
        
        if (shouldReload) {
          console.log('需要重新加载数据，开始获取新的分析数据')
          // 并行请求科目一和科目四的数据
          const results = await Promise.allSettled([
            this.analyzeWeaknesses('subject1'),
            this.analyzeWeaknesses('subject4')
          ])
          
          // 检查是否有成功加载的数据
          const successCount = results.filter(r => r.status === 'fulfilled' && r.value === true).length
          if (successCount > 0) {
            notificationService.success('分析成功，已生成学习报告')
          }
        } else {
          // 使用缓存的数据
          console.log('使用缓存的分析数据')
          // 检查是否有缓存的数据（从localStorage加载后，内存中应该有数据）
          const hasCachedData = this.analysisData.subject1.chapter_analysis.length > 0 || 
                               this.analysisData.subject4.chapter_analysis.length > 0
          
          if (hasCachedData) {
            console.log('有缓存数据，直接显示')
            // 自动展开第一个模块
            this.showChapterAnalysis = true
            // 使用nextTick确保DOM更新后再初始化图表
            this.$nextTick(() => {
              this.initChart()
            })
            // 立即结束加载状态
            this.loading = false
          } else {
            console.log('没有缓存数据，仍然需要加载')
            // 如果没有缓存数据，仍然需要加载
            await Promise.allSettled([
              this.analyzeWeaknesses('subject1'),
              this.analyzeWeaknesses('subject4')
            ])
          }
        }
      } catch (error) {
        console.error('加载数据失败:', error)
      } finally {
        this.loading = false
      }
    },

    async shouldReloadData() {
      try {
        // 并行获取当前最新的练习和考试时间
        const [practiceResponse, examResponse] = await Promise.allSettled([
          axios.get('/practice/last-practice-time'),
          axios.get('/practice/last-exam-time')
        ])
        
        const currentLastPracticeTime = practiceResponse.status === 'fulfilled' 
          ? practiceResponse.value.data.last_practice_time 
          : null
        const currentLastExamTime = examResponse.status === 'fulfilled' 
          ? examResponse.value.data.last_exam_time 
          : null
        
        console.log('数据更新检查:')
        console.log('上次练习时间:', this.lastPracticeTime)
        console.log('当前练习时间:', currentLastPracticeTime)
        console.log('上次考试时间:', this.lastExamTime)
        console.log('当前考试时间:', currentLastExamTime)
        
        let needsReload = false
        
        // 检查练习时间是否有变化
        // 将null和空字符串视为相等
        const lastPracticeTimeNormalized = this.lastPracticeTime || ''
        const currentLastPracticeTimeNormalized = currentLastPracticeTime || ''
        
        if (!this.lastPracticeTime && currentLastPracticeTime) {
          // 如果没有上次练习时间，但有当前练习时间，需要加载数据
          console.log('没有上次练习时间，但有当前练习时间，需要加载数据')
          this.lastPracticeTime = currentLastPracticeTime
          needsReload = true
        } else if (lastPracticeTimeNormalized !== currentLastPracticeTimeNormalized) {
          // 练习时间有变化，需要重新加载
          console.log('练习时间有变化，需要重新加载')
          this.lastPracticeTime = currentLastPracticeTime
          needsReload = true
        } else {
          console.log('练习时间没有变化')
        }
        
        // 检查考试时间是否有变化
        // 将null和空字符串视为相等
        const lastExamTimeNormalized = this.lastExamTime || ''
        const currentLastExamTimeNormalized = currentLastExamTime || ''
        
        if (!this.lastExamTime && currentLastExamTime) {
          // 如果没有上次考试时间，但有当前考试时间，需要加载数据
          console.log('没有上次考试时间，但有当前考试时间，需要加载数据')
          this.lastExamTime = currentLastExamTime
          needsReload = true
        } else if (lastExamTimeNormalized !== currentLastExamTimeNormalized) {
          // 考试时间有变化，需要重新加载
          console.log('考试时间有变化，需要重新加载')
          this.lastExamTime = currentLastExamTime
          needsReload = true
        } else {
          console.log('考试时间没有变化')
        }
        
        console.log('最终决定是否需要重新加载:', needsReload)
        return needsReload
      } catch (error) {
        console.error('检查数据更新状态失败:', error)
        // 如果检查失败，默认重新加载数据
        return true
      }
    },

    async refreshData() {
      // 强制重新加载数据
      this.loading = true
      try {
        // 获取最新的练习和考试时间
        await Promise.allSettled([
          this.getLastPracticeTime(),
          this.getLastExamTime()
        ])
        // 重新加载所有数据
        const results = await Promise.allSettled([
          this.analyzeWeaknesses('subject1'),
          this.analyzeWeaknesses('subject4')
        ])
        
        // 检查是否有成功加载的数据
        const successCount = results.filter(r => r.status === 'fulfilled' && r.value === true).length
        if (successCount > 0) {
          notificationService.success('数据刷新成功')
        } else {
          notificationService.error('数据刷新失败，请稍后重试')
        }
      } catch (error) {
        console.error('刷新数据失败:', error)
        notificationService.error('刷新数据失败，请稍后重试')
      } finally {
        this.loading = false
      }
    },

    async getRecommendedQuestions() {
      this.recommendDialog = true
      this.recommendLoading = true
      try {
        const response = await axios.post('/ai/recommend', {
          subject: this.activeTab,
          weak_chapters: this.analysisData.weak_chapters,
          question_count: 10
        })
        this.recommendedQuestions = response.data.questions
        if (this.recommendedQuestions.length > 0) {
          notificationService.success(`成功获取 ${this.recommendedQuestions.length} 道推荐题目`)
        } else {
          notificationService.info('暂无推荐题目')
        }
      } catch (error) {
        console.error('获取推荐题目失败:', error)
        notificationService.error('获取推荐题目失败，请稍后重试')
      } finally {
        this.recommendLoading = false
      }
    },

    goToQuestion(questionId) {
      this.recommendDialog = false
      this.$router.push(`/questions/${questionId}`)
    },
    
    generateStudyPlan() {
      this.planLoading = true
      
      // 模拟生成学习计划
      setTimeout(() => {
        const weakChapters = this.analysisData[this.activeTab].weak_chapters
        const plan = []
        
        // 生成7天学习计划
        for (let i = 1; i <= 7; i++) {
          const dayPlan = {
            day: `第${i}天`,
            title: '',
            tasks: []
          }
          
          if (i === 1) {
            dayPlan.title = '基础巩固'
            dayPlan.tasks = [
              '复习交通法规基础知识',
              '完成20道基础练习题',
              '整理错题本'
            ]
          } else if (i === 2 && weakChapters.length > 0) {
            dayPlan.title = `重点突破 - ${weakChapters[0]}`
            dayPlan.tasks = [
              `深入学习${weakChapters[0]}相关知识`,
              `完成30道${weakChapters[0]}相关练习题`,
              '查看解析，理解错误原因'
            ]
          } else if (i === 3 && weakChapters.length > 1) {
            dayPlan.title = `重点突破 - ${weakChapters[1]}`
            dayPlan.tasks = [
              `深入学习${weakChapters[1]}相关知识`,
              `完成30道${weakChapters[1]}相关练习题`,
              '查看解析，理解错误原因'
            ]
          } else if (i === 4) {
            dayPlan.title = '综合练习'
            dayPlan.tasks = [
              '完成一套模拟试题',
              '分析错题原因',
              '复习薄弱知识点'
            ]
          } else if (i === 5) {
            dayPlan.title = '强化训练'
            dayPlan.tasks = [
              '完成40道练习题',
              '重点关注之前的错题',
              '总结解题技巧'
            ]
          } else if (i === 6) {
            dayPlan.title = '模拟考试'
            dayPlan.tasks = [
              '完成一套完整的模拟考试',
              '分析考试结果',
              '针对薄弱环节进行最后冲刺'
            ]
          } else if (i === 7) {
            dayPlan.title = '考前准备'
            dayPlan.tasks = [
              '复习重点知识点',
              '回顾错题本',
              '调整心态，准备考试'
            ]
          }
          
          plan.push(dayPlan)
        }
        
        this.studyPlan = plan
        this.planLoading = false
        notificationService.success('学习计划生成成功，祝您学习顺利！')
      }, 1500)
    }
  }
}
</script>

<style scoped>
.learning-report-page {
  padding: 20px;
}

@media (max-width: 768px) {
  .learning-report-page {
    padding: 10px;
  }
  
  /* 图表响应式调整 */
  #chapterChart {
    height: 300px !important;
  }
  
  /* 表格横向滚动 */
  .overflow-x-auto {
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
  }
  
  /* 按钮高度适合触摸 */
  .full-width {
    min-height: 44px;
  }
  
  /* 网格布局调整为单列 */
  .grid-cols-1.md\:grid-cols-2 {
    grid-template-columns: 1fr;
  }
  
  /* 文字大小调整 */
  .text-h5 {
    font-size: 1.2rem;
  }
  
  .font-medium {
    font-size: 1rem;
  }
  
  .text-sm {
    font-size: 0.875rem;
  }
  
  .text-caption {
    font-size: 0.75rem;
  }
  
  /* 卡片间距调整 */
  .q-mb-4 {
    margin-bottom: 1rem;
  }
  
  .q-mt-4 {
    margin-top: 1rem;
  }
  
  /* 图表标题和图例调整 */
  .chart-title {
    font-size: 1rem;
  }
  
  .chart-legend {
    font-size: 0.75rem;
  }
}

/* 动画定义 */
@keyframes slideDown {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* 骨架屏样式 */
.skeleton {
  background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
  background-size: 200% 100%;
  animation: loading 1.5s ease-in-out infinite;
  border-radius: 4px;
}

@keyframes loading {
  0% {
    background-position: 200% 0;
  }
  100% {
    background-position: -200% 0;
  }
}
</style>
