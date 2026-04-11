<template>
  <q-page class="forum-page">
    <div class="forum-container">
      <!-- 论坛头部 -->
      <div class="forum-header">
        <h1 class="forum-title">驾考论坛</h1>
        <div class="header-buttons" v-if="isLoggedIn">
          <q-btn
            color="primary"
            icon="add"
            label="发布帖子"
            @click="showCreateDialog = true"
            class="q-mr-sm"
          />
          <q-btn
            color="secondary"
            icon="article"
            label="我的帖子"
            @click="goToMyPosts"
          />
        </div>
      </div>

      <!-- 推荐文章轮播图 -->
      <CarouselComponent />

      <!-- 板块标签 -->
      <div class="category-tabs">
        <q-tabs
          v-model="activeCategory"
          dense
          class="text-grey"
          active-color="primary"
          indicator-color="primary"
          align="left"
          narrow-indicator
        >
          <q-tab name="all" label="全部" />
          <q-tab
            v-for="category in categories"
            :key="category.id"
            :name="category.id"
            :label="category.name"
          />
        </q-tabs>
      </div>

      <!-- 搜索组件 -->
      <ForumSearch @search="handleSearch" />

      <!-- 帖子列表 -->
      <div class="posts-list">
        <q-card
          v-for="post in posts"
          :key="post.id"
          class="post-card q-mb-md"
          clickable
          @click="goToPostDetail(post.id)"
        >
          <q-card-section>
            <div class="post-header">
              <q-avatar size="40px" class="q-mr-sm cursor-pointer" @click.stop="goToUserPosts(post.user.id)">
                <img v-if="post.user.avatar" :src="getImageUrl(post.user.avatar)" alt="用户头像" />
                <q-icon v-else name="person" size="24px" />
              </q-avatar>
              <div class="post-meta">
                <div class="post-author cursor-pointer" @click.stop="goToUserPosts(post.user.id)">{{ post.user.username }}</div>
                <div class="post-time">{{ formatTime(post.created_at) }}</div>
              </div>
              <div class="header-right">
                <q-chip
                  v-if="!post.is_read" 
                  size="sm"
                  color="primary"
                  text-color="white"
                  class="q-mr-sm"
                >
                  未读
                </q-chip>
                <q-chip
                  size="sm"
                  :color="getCategoryColor(post.category_id)"
                  text-color="white"
                >
                  {{ getCategoryName(post.category_id) }}
                </q-chip>
              </div>
            </div>
          </q-card-section>

          <q-card-section>
            <div class="post-title">{{ post.title }}</div>
            <div class="post-content" v-html="truncateContent(post.content).replace(/\n/g, '<br>')"></div>
            
            <!-- 图片预览 -->
            <div v-if="post.images && post.images.length > 0" class="post-images">
              <q-img
                v-for="(image, index) in post.images.slice(0, 3)"
                :key="`post-${post.id}-img-${index}`"
                :src="getImageUrl(image)"
                style="width: 80px; height: 80px; object-fit: cover; margin-right: 8px"
                class="rounded"
              />
              <div v-if="post.images.length > 3" class="image-count">{{ post.images.length }}张</div>
            </div>
          </q-card-section>

          <q-card-section>
            <div class="post-stats">
              <div class="stat-item">
                <q-icon name="visibility" size="16px" />
                <span>{{ post.view_count }}</span>
              </div>
              <div class="stat-item">
                <q-icon name="chat_bubble" size="16px" />
                <span>{{ post.reply_count }}</span>
              </div>
              <div class="stat-item">
                <q-icon name="thumb_up" size="16px" />
                <span>{{ post.like_count }}</span>
              </div>
            </div>
          </q-card-section>
        </q-card>

        <!-- 空状态 -->
        <div v-if="posts.length === 0 && !loading" class="empty-state">
          <q-icon name="forum" size="64px" color="grey-4" />
          <div class="text-grey q-mt-md">暂无帖子，快来发布第一个帖子吧！</div>
        </div>
      </div>

      <!-- 分页 -->
      <div class="pagination q-mt-md" v-if="total > 0">
        <q-pagination
          v-model="page"
          :max="Math.ceil(total / pageSize)"
          :max-pages="6"
          boundary-numbers
          direction-links
          @update:model-value="fetchPosts"
        />
      </div>
    </div>

    <!-- 发布帖子对话框 -->
    <q-dialog v-model="showCreateDialog" persistent no-focus>
      <q-card style="min-width: 500px; max-width: 90vw">
        <q-card-section class="row items-center">
          <div class="text-h6">发布新帖子</div>
          <q-space />
          <q-btn icon="close" flat round dense v-close-popup />
        </q-card-section>

        <q-card-section>
          <q-form @submit="createPost">
            <q-select
              v-model="newPost.category_id"
              :options="categoryOptions"
              label="选择板块"
              option-value="id"
              option-label="name"
              emit-value
              map-options
              outlined
              dense
              class="q-mb-md"
              :rules="[val => val || '请选择板块']"
            />

            <q-input
              v-model="newPost.title"
              label="标题"
              outlined
              dense
              class="q-mb-md"
              :rules="[val => val && val.length >= 2 || '标题至少2个字符']"
            />

            <!-- 内容编辑器 -->
            <div class="q-mb-md">
              <div class="text-subtitle2 q-mb-sm">内容</div>
              <ContentEditor v-model="newPost.content_blocks" />
            </div>

            <div class="row justify-end">
              <q-btn label="取消" flat v-close-popup class="q-mr-sm" />
              <q-btn
                label="发布"
                type="submit"
                color="primary"
                :loading="creating"
              />
            </div>
          </q-form>
        </q-card-section>
      </q-card>
    </q-dialog>
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from 'src/stores/auth-store'
import axios from 'axios'
import ForumSearch from 'src/components/ForumSearch.vue'
import ContentEditor from 'src/components/ContentEditor.vue'
import CarouselComponent from 'src/components/CarouselComponent.vue'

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
const authStore = useAuthStore()

const isLoggedIn = computed(() => authStore.isAuthenticated)

const categories = ref([])
const posts = ref([])
const loading = ref(false)
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const activeCategory = ref('all')
const searchQuery = ref('')

const showCreateDialog = ref(false)
const creating = ref(false)

const newPost = ref({
  title: '',
  content: '',
  category_id: null,
  images: [],
  content_blocks: []
})

const categoryOptions = computed(() => {
  return categories.value.map(cat => ({
    id: cat.id,
    name: cat.name
  }))
})

const fetchCategories = async () => {
  try {
    const response = await axios.get('/forum/categories')
    categories.value = response.data
  } catch (error) {
    console.error('获取板块失败:', error)
  }
}

const fetchPosts = async () => {
  try {
    const params = {
      page: page.value,
      page_size: pageSize.value
    }
    
    if (activeCategory.value !== 'all') {
      params.category_id = activeCategory.value
    }
    
    if (searchQuery.value) {
      params.search = searchQuery.value
    }
    
    const response = await axios.get('/forum/posts', { params })
    posts.value = response.data.items
    total.value = response.data.total
  } catch (error) {
    console.error('获取帖子失败:', error)
  }
}

const handleSearch = (query) => {
  searchQuery.value = query
  page.value = 1
  fetchPosts()
}

const createPost = async () => {
  creating.value = true
  try {
    // 构建提交数据
    const postData = {
      title: newPost.value.title,
      content: newPost.value.content,
      category_id: newPost.value.category_id,
      images: newPost.value.images,
      content_blocks: newPost.value.content_blocks
    }
    
    await axios.post('/forum/posts', postData)
    showCreateDialog.value = false
    resetNewPost()
    fetchPosts()
  } catch (error) {
    console.error('发布帖子失败:', error)
  } finally {
    creating.value = false
  }
}

const resetNewPost = () => {
  newPost.value = {
    title: '',
    content: '',
    category_id: null,
    images: [],
    content_blocks: []
  }
}

const goToPostDetail = (postId) => {
  router.push(`/forum/post/${postId}`)
}

const goToUserPosts = (userId) => {
  router.push(`/forum/user/${userId}`)
}

const goToMyPosts = () => {
  router.push('/forum/my-posts')
}

const formatTime = (time) => {
  const date = new Date(time)
  const now = new Date()
  const diff = now - date

  // 小于1小时显示分钟
  if (diff < 3600000) {
    const minutes = Math.floor(diff / 60000)
    return minutes < 1 ? '刚刚' : `${minutes}分钟前`
  }

  // 小于24小时显示小时
  if (diff < 86400000) {
    return `${Math.floor(diff / 3600000)}小时前`
  }

  // 小于7天显示天数
  if (diff < 604800000) {
    return `${Math.floor(diff / 86400000)}天前`
  }

  // 否则显示日期
  return date.toLocaleDateString('zh-CN')
}

const truncateContent = (content) => {
  if (content.length > 100) {
    return content.substring(0, 100) + '...'
  }
  return content
}

const getCategoryColor = (categoryId) => {
  const colors = {
    1: 'primary',
    2: 'secondary',
    3: 'accent'
  }
  return colors[categoryId] || 'grey'
}

const getCategoryName = (categoryId) => {
  const category = categories.value.find(c => c.id === categoryId)
  return category ? category.name : '未知板块'
}

// 监听板块切换
watch(activeCategory, () => {
  page.value = 1
  fetchPosts()
})

onMounted(() => {
  fetchCategories()
  fetchPosts()
})
</script>

<style scoped>
.forum-page {
  padding: 20px;
  padding-bottom: 80px; /* 为底部导航栏留出空间 */
}

.forum-container {
  max-width: 800px;
  margin: 0 auto;
}

.forum-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}

.header-buttons {
  display: flex;
  align-items: center;
}

.forum-title {
  margin: 0;
  font-size: 24px;
  font-weight: 600;
}

.category-tabs {
  margin-bottom: 20px;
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
  align-items: center;
  margin-bottom: 12px;
}

.header-right {
  display: flex;
  align-items: center;
  margin-left: auto;
}

.post-meta {
  flex: 1;
}

.post-author {
  font-weight: 500;
  color: #333;
}

.post-time {
  font-size: 12px;
  color: #999;
}

.post-title {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 8px;
  color: #333;
}

.post-content {
  color: #666;
  line-height: 1.6;
}

.post-stats {
  display: flex;
  gap: 24px;
  padding: 12px 16px;
  border-top: 1px solid #eee;
  width: 100%;
  box-sizing: border-box;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #999;
  font-size: 14px;
  white-space: nowrap;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
}

.pagination {
  display: flex;
  justify-content: center;
}

.image-upload {
  border: 1px dashed #ccc;
  border-radius: 8px;
  padding: 15px;
}

.image-preview-list {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.image-preview-item {
  position: relative;
  width: 80px;
  height: 80px;
  border-radius: 8px;
  overflow: hidden;
}

.image-preview-item img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.image-preview-item .delete-btn {
  position: absolute;
  top: 2px;
  right: 2px;
}

.add-image-btn {
  width: 80px;
  height: 80px;
  border: 2px dashed #ccc;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
}
</style>
