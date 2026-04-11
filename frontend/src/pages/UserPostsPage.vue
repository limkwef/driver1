<template>
  <q-page class="user-posts-page">
    <div class="container">
      <div class="header">
        <q-btn
          flat
          icon="arrow_back"
          label="返回"
          @click="goBack"
          class="q-mb-md"
        />
        
        <div class="user-info" v-if="user">
          <q-avatar size="100px" class="q-mr-md">
            <img v-if="user.avatar" :src="getImageUrl(user.avatar)" alt="头像" />
            <q-icon v-else name="person" size="60px" />
          </q-avatar>
          <div>
            <h1 class="text-h4">{{ user.username }}</h1>
            <div class="q-mt-sm">
              <q-btn
                v-if="isLoggedIn && userId !== currentUserId"
                :color="isFollowing ? 'grey' : 'primary'"
                :label="isFollowing ? '已关注' : '关注'"
                :icon="isFollowing ? 'check' : 'person_add'"
                @click="toggleFollow"
                class="q-mr-sm"
              />
              <q-btn
                v-if="isLoggedIn && userId !== currentUserId && isMutualFollowing"
                color="secondary"
                label="私信"
                icon="chat"
                @click="openConversation"
              />
            </div>
          </div>
        </div>
      </div>

      <div class="search-section q-mt-md q-mb-md">
        <q-input
          v-model="searchQuery"
          placeholder="搜索帖子..."
          clearable
          @keyup.enter="fetchUserPosts"
        >
          <template #append>
            <q-btn icon="search" @click="fetchUserPosts" />
          </template>
        </q-input>
      </div>

      <div v-if="loading" class="loading">
        <q-spinner size="40px" color="primary" />
        <div class="text-grey q-mt-sm">加载中...</div>
      </div>

      <div v-else-if="posts.length === 0" class="empty-state">
        <q-icon name="article" size="64px" color="grey-4" />
        <div class="text-grey q-mt-md">该用户还没有发布任何帖子</div>
      </div>

      <div v-else class="posts-list">
        <q-card
          v-for="post in posts"
          :key="post.id"
          class="post-card q-mb-md cursor-pointer"
          @click="goToPostDetail(post.id)"
        >
          <q-card-section>
            <div class="post-header">
              <div class="user-info-small">
                <q-avatar size="40px" class="q-mr-sm">
                  <img v-if="post.user_avatar" :src="getImageUrl(post.user_avatar)" alt="用户头像" />
                  <q-icon v-else name="person" size="24px" />
                </q-avatar>
                <div>
                  <div class="text-subtitle1">{{ post.username }}</div>
                  <div class="text-caption text-grey">{{ formatTime(post.created_at) }}</div>
                </div>
              </div>
              <div class="header-right">
                <q-badge
                  v-if="!post.is_read" 
                  color="primary"
                  class="q-mr-sm"
                >
                  未读
                </q-badge>
                <q-badge :color="getCategoryColor(post.category_id)">
                  {{ getCategoryName(post.category_id) }}
                </q-badge>
              </div>
            </div>

            <h3 class="post-title q-mt-sm">{{ post.title }}</h3>
            <div class="post-content">{{ truncateContent(post.content) }}</div>

            <div v-if="post.images && post.images.length > 0" class="post-images q-mt-sm">
              <q-img
                v-for="(image, index) in post.images.slice(0, 3)"
                :key="`post-${post.id}-img-${index}`"
                :src="getImageUrl(image)"
                style="width: 80px; height: 80px; object-fit: cover"
                class="rounded q-mr-sm"
              />
              <div v-if="post.images.length > 3" class="image-count">
                +{{ post.images.length - 3 }}
              </div>
            </div>

            <div class="post-stats q-mt-sm">
              <div class="stat-item">
                <q-icon name="thumb_up" size="16px" />
                <span>{{ post.like_count }}</span>
              </div>
              <div class="stat-item">
                <q-icon name="chat_bubble" size="16px" />
                <span>{{ post.reply_count }}</span>
              </div>
              <div class="stat-item">
                <q-icon name="visibility" size="16px" />
                <span>{{ post.view_count }}</span>
              </div>
            </div>
          </q-card-section>
        </q-card>

        <!-- 分页 -->
        <div class="pagination q-mt-md" v-if="total > 0">
          <q-pagination
            v-model="page"
            :max="Math.ceil(total / pageSize)"
            :max-pages="6"
            boundary-numbers
            direction-links
            @update:model-value="fetchUserPosts"
          />
        </div>
      </div>
    </div>
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useQuasar } from 'quasar'
import { useAuthStore } from 'src/stores/auth-store'
import axios from 'axios'

const route = useRoute()
const router = useRouter()
const $q = useQuasar()
const authStore = useAuthStore()

const userId = computed(() => parseInt(route.params.userId))
const isLoggedIn = computed(() => authStore.isAuthenticated)
const currentUserId = computed(() => authStore.user?.id)

const user = ref(null)
const posts = ref([])
const loading = ref(false)
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const searchQuery = ref('')
const categories = ref([])
const isFollowing = ref(false)
const isMutualFollowing = ref(false)

// 后端基础URL
const API_BASE_URL = 'http://127.0.0.1:8000'

// 处理图片URL
const getImageUrl = (url) => {
  if (!url) return ''
  if (url.startsWith('http://') || url.startsWith('https://')) {
    return url
  }
  return API_BASE_URL + url
}

// 获取用户信息
const fetchUserInfo = async () => {
  try {
    const response = await axios.get(`/user/users/${userId.value}`)
    user.value = response.data
  } catch (error) {
    console.error('获取用户信息失败:', error)
  }
}

// 获取用户帖子
const fetchUserPosts = async () => {
  try {
    const response = await axios.get(`/forum/users/${userId.value}/posts`, {
      params: {
        search: searchQuery.value,
        page: page.value,
        page_size: pageSize.value
      }
    })
    posts.value = response.data.items
    total.value = response.data.total
  } catch (error) {
    console.error('获取用户帖子失败:', error)
  }
}

// 获取板块信息
const fetchCategories = async () => {
  try {
    const response = await axios.get('/forum/categories')
    categories.value = response.data
  } catch (error) {
    console.error('获取板块失败:', error)
  }
}

// 格式化时间
const formatTime = (time) => {
  const date = new Date(time)
  const now = new Date()
  const diff = now - date

  if (diff < 3600000) {
    const minutes = Math.floor(diff / 60000)
    return minutes < 1 ? '刚刚' : `${minutes}分钟前`
  }
  if (diff < 86400000) {
    return `${Math.floor(diff / 3600000)}小时前`
  }
  if (diff < 604800000) {
    return `${Math.floor(diff / 86400000)}天前`
  }
  return date.toLocaleDateString('zh-CN')
}

// 截断内容
const truncateContent = (content) => {
  if (content.length > 100) {
    return content.substring(0, 100) + '...'
  }
  return content
}

// 获取板块颜色
const getCategoryColor = (categoryId) => {
  const categoryColors = {
    1: 'primary',
    2: 'secondary',
    3: 'accent'
  }
  return categoryColors[categoryId] || 'grey'
}

// 获取板块名称
const getCategoryName = (categoryId) => {
  const category = categories.value.find(cat => cat.id === categoryId)
  return category ? category.name : '未知板块'
}

// 检查是否已关注
const checkFollowStatus = async () => {
  if (!isLoggedIn.value) return
  
  try {
    const response = await axios.get('/forum/my/following')
    const followingIds = response.data.map(user => user.id)
    isFollowing.value = followingIds.includes(userId.value)
  } catch (error) {
    console.error('检查关注状态失败:', error)
  }
}

// 切换关注状态
const toggleFollow = async () => {
  if (!isLoggedIn.value) {
    $q.notify({
      type: 'warning',
      message: '请先登录'
    })
    return
  }
  
  try {
    const response = await axios.post(`/forum/users/${userId.value}/follow`)
    isFollowing.value = response.data.following
    $q.notify({
      type: 'positive',
      message: response.data.message
    })
  } catch (error) {
    console.error('操作失败:', error)
    $q.notify({
      type: 'negative',
      message: '操作失败，请重试'
    })
  }
}

// 跳转到帖子详情
const goToPostDetail = (postId) => {
  router.push(`/forum/post/${postId}`)
}

// 检查是否相互关注
const checkMutualFollowing = async () => {
  if (!isLoggedIn.value) return
  
  try {
    const response = await axios.get('/forum/my/followers')
    const followerIds = response.data.map(user => user.id)
    const isFollower = followerIds.includes(userId.value)
    isMutualFollowing.value = isFollowing.value && isFollower
  } catch (error) {
    console.error('检查相互关注状态失败:', error)
  }
}

// 打开对话
const openConversation = () => {
  router.push(`/messages/conversation/${userId.value}`)
}

// 返回
const goBack = () => {
  router.back()
}

// 初始化
onMounted(async () => {
  await fetchCategories()
  await fetchUserInfo()
  await checkFollowStatus()
  await checkMutualFollowing()
  await fetchUserPosts()
})
</script>

<style scoped>
.user-posts-page {
  padding: 20px;
}

.container {
  max-width: 800px;
  margin: 0 auto;
}

.user-info {
  display: flex;
  align-items: center;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
  margin-bottom: 20px;
}

.search-section {
  max-width: 600px;
  margin: 0 auto;
}

.loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 40px 0;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 60px 0;
}

.posts-list {
  max-width: 800px;
  margin: 0 auto;
}

.post-card {
  transition: transform 0.2s, box-shadow 0.2s;
}

.post-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.post-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.user-info-small {
  display: flex;
  align-items: center;
}

.post-title {
  font-weight: 600;
  margin-bottom: 8px;
}

.post-content {
  color: #666;
  line-height: 1.5;
  margin-bottom: 12px;
}

.post-images {
  display: flex;
  align-items: center;
}

.image-count {
  width: 80px;
  height: 80px;
  background: #f0f0f0;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  color: #666;
}

.post-stats {
  display: flex;
  gap: 24px;
  padding: 12px 16px;
  border-top: 1px solid #eee;
  color: #666;
  font-size: 14px;
  width: 100%;
  box-sizing: border-box;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 8px;
  white-space: nowrap;
}

.pagination {
  display: flex;
  justify-content: center;
}

@media (max-width: 768px) {
  .user-posts-page {
    padding: 10px;
  }
  
  .user-info {
    flex-direction: column;
    text-align: center;
  }
  
  .user-info .q-avatar {
    margin-right: 0;
    margin-bottom: 12px;
  }
}
</style>
