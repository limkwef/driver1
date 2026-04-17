<template>
  <q-page class="my-posts-page">
    <div class="my-posts-container">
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
        <h1 class="page-title">我的帖子</h1>
      </div>

      <!-- 搜索组件 -->
      <ForumSearch @search="handleSearch" />

      <!-- 帖子列表 -->
      <div class="posts-list" v-if="!loading">
        <q-card
          v-for="post in posts"
          :key="post.id"
          class="post-card q-mb-md"
          clickable
          @click="goToPostDetail(post.id)"
        >
          <q-card-section>
            <div class="post-header">
              <q-avatar size="40px" class="q-mr-sm">
                <img v-if="post.user.avatar" :src="getImageUrl(post.user.avatar)" alt="用户头像" />
                <q-icon v-else name="person" size="24px" />
              </q-avatar>
              <div class="post-meta">
                <div class="post-author">{{ post.user.username }}</div>
                <div class="post-time">{{ formatTime(post.created_at) }}</div>
              </div>
              <q-chip
                size="sm"
                :color="getCategoryColor(post.category_id)"
                text-color="white"
                class="q-ml-auto"
              >
                {{ getCategoryName(post.category_id) }}
              </q-chip>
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

          <q-card-section class="post-stats">
            <div class="stat-item">
              <q-icon name="visibility" size="18px" />
              <span>{{ post.view_count }}</span>
            </div>
            <div class="stat-item">
              <q-icon name="chat_bubble_outline" size="18px" />
              <span>{{ post.reply_count }}</span>
            </div>
            <div class="stat-item">
              <q-icon name="thumb_up_outlined" size="18px" />
              <span>{{ post.like_count }}</span>
            </div>
          </q-card-section>

          <!-- 操作按钮 -->
          <q-card-section class="post-actions">
            <q-btn
              flat
              icon="edit"
              label="编辑"
              color="primary"
              size="sm"
              class="q-mr-sm"
              @click.stop="editPost(post)"
            />
            <q-btn
              flat
              icon="delete"
              label="删除"
              color="negative"
              size="sm"
              @click.stop="deletePost(post.id)"
            />
          </q-card-section>
        </q-card>

        <!-- 空状态 -->
        <div v-if="posts.length === 0" class="empty-state">
          <q-icon name="article" size="64px" color="grey-4" />
          <div class="text-h6 q-mt-md">暂无帖子</div>
          <div class="text-grey q-mt-sm">您还没有发布过帖子</div>
          <q-btn
            color="primary"
            label="发布帖子"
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
      <div v-if="!loading && posts.length > 0" class="pagination">
        <q-pagination
          v-model="page"
          :max="Math.ceil(total / pageSize)"
          :boundary-links="true"
          :max-pages="5"
          @update:model-value="fetchMyPosts"
        />
      </div>

      <!-- 编辑帖子对话框 -->
      <q-dialog v-model="showEditDialog" persistent no-focus>
        <q-card style="min-width: 500px; max-width: 90vw">
          <q-card-section>
            <div class="text-h6">编辑帖子</div>
          </q-card-section>
          <q-card-section>
            <q-form @submit="submitEdit">
              <!-- 板块选择 -->
              <q-select
                v-model="editingPost.category_id"
                :options="categoryOptions"
                option-label="name"
                option-value="id"
                label="选择板块"
                required
                class="q-mb-md"
              />

              <!-- 标题输入 -->
              <q-input
                v-model="editingPost.title"
                label="标题"
                required
                class="q-mb-md"
              />

              <!-- 内容编辑器 -->
              <div class="q-mb-md">
                <div class="text-subtitle2 q-mb-sm">内容</div>
                <ContentEditor v-model="editingPost.content_blocks" />
              </div>

              <!-- 提交按钮 -->
              <div class="q-mt-md flex justify-end">
                <q-btn
                  label="取消"
                  class="q-mr-sm"
                  @click="showEditDialog = false"
                />
                <q-btn
                  label="保存"
                  color="primary"
                  type="submit"
                  :disable="saving"
                />
              </div>
            </q-form>
          </q-card-section>
        </q-card>
      </q-dialog>
    </div>
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useQuasar } from 'quasar'

import axios from 'axios'
import ForumSearch from 'src/components/ForumSearch.vue'
import ContentEditor from 'src/components/ContentEditor.vue'

// 后端基础URL
const API_BASE_URL = 'http://127.0.0.1:8000'

// 处理图片URL
const getImageUrl = (url) => {
  if (!url || url === 'null' || url === 'undefined') {
    return ''
  }
  // 如果是完整URL，直接返回
  if (url.startsWith('http://') || url.startsWith('https://')) {
    return url
  }
  // 如果是相对路径，添加基础URL
  return API_BASE_URL + url
}

const router = useRouter()
const $q = useQuasar()

const categories = ref([])
const posts = ref([])
const loading = ref(false)
const saving = ref(false)
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const searchQuery = ref('')

const showEditDialog = ref(false)
const editingPost = ref({
  id: null,
  title: '',
  content: '',
  category_id: null,
  images: []
})

const categoryOptions = computed(() => {
  return categories.value.map(cat => ({
    id: cat.id,
    name: cat.name
  }))
})

// 获取板块列表
const fetchCategories = async () => {
  try {
    const response = await axios.get('/forum/categories')
    categories.value = response.data
  } catch (error) {
    console.error('获取板块失败:', error)
  }
}

// 获取我的帖子
const fetchMyPosts = async () => {
  loading.value = true
  try {
    const params = {
      page: page.value,
      page_size: pageSize.value
    }

    if (searchQuery.value) {
      params.search = searchQuery.value
    }

    const response = await axios.get('/forum/my/posts', {
      params
    })
    posts.value = response.data.items
    total.value = response.data.total
  } catch (error) {
    console.error('获取我的帖子失败:', error)
    $q.notify({
      type: 'negative',
      message: '获取我的帖子失败'
    })
  } finally {
    loading.value = false
  }
}

const handleSearch = (query) => {
  searchQuery.value = query
  page.value = 1
  fetchMyPosts()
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
    1: 'primary',    // 经验分享
    2: 'secondary',  // 求助问答
    3: 'accent'      // 考试交流
  }
  return categoryColors[categoryId] || 'grey'
}

// 获取板块名称
const getCategoryName = (categoryId) => {
  const category = categories.value.find(cat => cat.id === categoryId)
  return category ? category.name : '未知板块'
}

// 编辑帖子
const editPost = (post) => {
  editingPost.value = {
    id: post.id,
    title: post.title,
    content: post.content,
    category_id: post.category_id,
    images: post.images || [],
    content_blocks: post.content_blocks || []
  }
  // 确保板块列表已加载
  if (categories.value.length === 0) {
    fetchCategories()
  }
  showEditDialog.value = true
}

// 提交编辑
const submitEdit = async () => {
  saving.value = true
  try {
    await axios.put(`/forum/posts/${editingPost.value.id}`, editingPost.value)
    $q.notify({
      type: 'positive',
      message: '帖子编辑成功！'
    })
    showEditDialog.value = false
    fetchMyPosts()
  } catch (error) {
    console.error('编辑帖子失败:', error)
    $q.notify({
      type: 'negative',
      message: '编辑帖子失败'
    })
  } finally {
    saving.value = false
  }
}

// 删除帖子
const deletePost = (postId) => {
  $q.dialog({
    title: '确认删除',
    message: '确定要删除这个帖子吗？删除后无法恢复。',
    cancel: true,
    persistent: true
  }).onOk(async () => {
    try {
      await axios.delete(`/forum/posts/${postId}`)
      $q.notify({
        type: 'positive',
        message: '帖子删除成功'
      })
      fetchMyPosts()
    } catch (error) {
      console.error('删除帖子失败:', error)
      $q.notify({
        type: 'negative',
        message: '删除帖子失败'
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

// 去论坛发布帖子
const goToForum = () => {
  router.push('/forum')
}

// 初始化
onMounted(() => {
  fetchCategories()
  fetchMyPosts()
})
</script>

<style scoped>
.my-posts-page {
  padding: 20px;
}

.my-posts-container {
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

.post-card {
  transition: all 0.3s ease;
}

.post-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.post-header {
  display: flex;
  align-items: center;
}

.post-meta {
  flex: 1;
}

.post-author {
  font-weight: 500;
  margin-bottom: 4px;
}

.post-time {
  font-size: 12px;
  color: #666;
}

.post-title {
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 10px;
}

.post-content {
  color: #333;
  line-height: 1.5;
  margin-bottom: 15px;
}

.post-images {
  display: flex;
  align-items: center;
  margin-top: 10px;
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
  font-size: 14px;
  color: #666;
  white-space: nowrap;
}

.post-actions {
  display: flex;
  justify-content: flex-end;
  padding-top: 10px;
  border-top: 1px solid #eee;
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
  display: flex;
  justify-content: center;
  margin-top: 30px;
}
</style>
