<template>
  <q-page class="my-comments-page">
    <div class="my-comments-container">
      <!-- 页面标题 -->
      <div class="page-header">
        <q-btn
          flat
          icon="arrow_back"
          label="返回论坛"
          color="primary"
          class="q-mb-md"
          @click="goBack"
        />
        <h1 class="page-title">我的评论</h1>
      </div>

      <!-- 评论列表 -->
      <div class="comments-list" v-if="!loading">
        <q-card
          v-for="comment in comments"
          :key="comment.id"
          class="comment-card q-mb-md"
        >
          <q-card-section>
            <div class="comment-header">
              <q-avatar size="36px" class="q-mr-sm">
                <q-icon name="person" />
              </q-avatar>
              <div class="comment-meta">
                <div class="comment-author">{{ comment.user.username }}</div>
                <div class="comment-time">{{ formatTime(comment.created_at) }}</div>
              </div>
              <q-btn
                flat
                icon="delete"
                color="negative"
                size="sm"
                class="q-ml-auto"
                @click="deleteComment(comment.id)"
              />
            </div>
          </q-card-section>

          <q-card-section>
            <!-- 所属帖子信息 -->
            <div class="post-reference">
              <span class="post-label">回复帖子：</span>
              <span class="post-link" @click="goToPostDetail(comment.post_id)">
                {{ getPostTitle(comment.post_id) }}
              </span>
            </div>

            <div class="comment-content q-mt-md">{{ comment.content }}</div>

            <!-- 评论图片 -->
            <div v-if="comment.images && comment.images.length > 0" class="comment-images q-mt-md">
              <q-img
                v-for="(image, index) in comment.images.slice(0, 3)"
                :key="`comment-${comment.id}-img-${index}`"
                :src="getImageUrl(image)"
                style="width: 80px; height: 80px; object-fit: cover; margin-right: 8px"
                class="rounded"
              />
              <div v-if="comment.images.length > 3" class="image-count">{{ comment.images.length }}张</div>
            </div>
          </q-card-section>

          <q-card-section class="comment-stats">
            <div class="stat-item">
              <q-icon name="thumb_up_outlined" size="18px" />
              <span>{{ comment.like_count }}</span>
            </div>
          </q-card-section>
        </q-card>

        <!-- 空状态 -->
        <div v-if="comments.length === 0" class="empty-state">
          <q-icon name="comment" size="64px" color="grey-4" />
          <div class="text-h6 q-mt-md">暂无评论</div>
          <div class="text-grey q-mt-sm">您还没有发表过评论</div>
          <q-btn
            color="primary"
            label="去论坛逛逛"
            class="q-mt-md"
            @click="goToForum"
          />
        </div>
      </div>

      <!-- 加载状态 -->
      <div v-else class="loading-state">
        <q-spinner size="40px" color="primary" />
        <div class="text-grey q-mt-sm">加载中...</div>
      </div>

      <!-- 分页 -->
      <div v-if="!loading && comments.length > 0" class="pagination">
        <q-pagination
          v-model="page"
          :max="Math.ceil(total / pageSize)"
          :boundary-links="true"
          :max-pages="5"
          @update:model-value="fetchMyComments"
        />
      </div>
    </div>
  </q-page>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useQuasar } from 'quasar'
import axios from 'axios'

// 后端基础URL
const API_BASE_URL = 'http://127.0.0.1:8000'

// 处理图片URL
const getImageUrl = (url) => {
  if (!url) return ''
  // 如果是完整URL，直接返回
  if (url.startsWith('http://') || url.startsWith('https://')) {
    return url
  }
  // 如果是相对路径，添加基础URL
  return API_BASE_URL + url
}

const router = useRouter()
const $q = useQuasar()


const comments = ref([])
const loading = ref(false)
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const postsCache = ref({})

// 获取我的评论
const fetchMyComments = async () => {
  loading.value = true
  try {
    const response = await axios.get('/forum/my/comments', {
      params: {
        page: page.value,
        page_size: pageSize.value
      }
    })
    comments.value = response.data
    total.value = response.data.length

    // 预加载帖子信息
    for (const comment of comments.value) {
      if (!postsCache.value[comment.post_id]) {
        await fetchPostTitle(comment.post_id)
      }
    }
  } catch (error) {
    console.error('获取我的评论失败:', error)
    $q.notify({
      type: 'negative',
      message: '获取我的评论失败'
    })
  } finally {
    loading.value = false
  }
}

// 获取帖子标题
const fetchPostTitle = async (postId) => {
  try {
    const response = await axios.get(`/forum/posts/${postId}`)
    postsCache.value[postId] = response.data.title
  } catch (error) {
    console.error('获取帖子标题失败:', error)
    postsCache.value[postId] = '未知帖子'
  }
}

// 获取缓存的帖子标题
const getPostTitle = (postId) => {
  return postsCache.value[postId] || '加载中...'
}

// 格式化时间
const formatTime = (time) => {
  const now = new Date()
  const target = new Date(time)
  const diff = now - target

  const seconds = Math.floor(diff / 1000)
  const minutes = Math.floor(seconds / 60)
  const hours = Math.floor(minutes / 60)
  const days = Math.floor(hours / 24)

  if (days > 0) return `${days}天前`
  if (hours > 0) return `${hours}小时前`
  if (minutes > 0) return `${minutes}分钟前`
  return '刚刚'
}

// 删除评论
const deleteComment = (commentId) => {
  $q.dialog({
    title: '确认删除',
    message: '确定要删除这条评论吗？',
    cancel: true,
    persistent: true
  }).onOk(async () => {
    try {
      await axios.delete(`/forum/comments/${commentId}`)
      $q.notify({
        type: 'positive',
        message: '评论删除成功'
      })
      fetchMyComments()
    } catch (error) {
      console.error('删除评论失败:', error)
      $q.notify({
        type: 'negative',
        message: '删除评论失败'
      })
    }
  })
}

// 跳转到帖子详情
const goToPostDetail = (postId) => {
  router.push(`/forum/post/${postId}`)
}

// 返回论坛
const goBack = () => {
  router.push('/forum')
}

// 去论坛
const goToForum = () => {
  router.push('/forum')
}

// 初始化
onMounted(() => {
  fetchMyComments()
})
</script>

<style scoped>
.my-comments-page {
  padding: 20px;
}

.my-comments-container {
  max-width: 800px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 30px;
}

.page-title {
  font-size: 24px;
  font-weight: bold;
  margin: 0 0 20px 0;
}

.comment-card {
  transition: all 0.3s ease;
}

.comment-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.comment-header {
  display: flex;
  align-items: center;
}

.comment-meta {
  flex: 1;
}

.comment-author {
  font-weight: 500;
  margin-bottom: 4px;
}

.comment-time {
  font-size: 12px;
  color: #666;
}

.post-reference {
  font-size: 14px;
  color: #666;
  padding: 8px 12px;
  background-color: #f5f5f5;
  border-radius: 4px;
}

.post-label {
  color: #999;
}

.post-link {
  color: #2196F3;
  cursor: pointer;
  font-weight: 500;
}

.post-link:hover {
  text-decoration: underline;
}

.comment-content {
  color: #333;
  line-height: 1.6;
}

.comment-images {
  display: flex;
  align-items: center;
}

.image-count {
  width: 80px;
  height: 80px;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #f5f5f5;
  border-radius: 4px;
  font-size: 14px;
  color: #666;
}

.comment-stats {
  display: flex;
  gap: 20px;
  padding-top: 10px;
  border-top: 1px solid #eee;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 14px;
  color: #666;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
}

.loading-state {
  text-align: center;
  padding: 60px 20px;
}

.pagination {
  margin-top: 30px;
  display: flex;
  justify-content: center;
}
</style>
