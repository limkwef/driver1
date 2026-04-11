<template>
  <q-page class="admin-posts-page">
    <div class="page-container">
      <div class="header">
        <h1>帖子管理</h1>
        <q-btn
          color="primary"
          icon="arrow_back"
          label="返回"
          @click="goBack"
          class="back-btn"
        />
      </div>

      <!-- 批量操作工具栏 -->
      <q-card v-if="selectedPosts.length > 0" class="batch-actions-card">
        <div class="batch-actions">
          <span class="selected-count">已选择 {{ selectedPosts.length }} 个帖子</span>
          <div class="batch-buttons">
            <q-btn
              dense
              icon="delete"
              label="批量删除"
              color="negative"
              size="sm"
              class="batch-btn"
              @click="confirmBatchDelete"
            />
          </div>
        </div>
      </q-card>

      <q-card class="posts-card">
        <q-table
          :rows="posts"
          :columns="columns"
          row-key="id"
          :loading="loading"
          v-model:selected="selectedPosts"
          selection="multiple"
          flat
          bordered
          class="posts-table"
        >
          <template v-slot:body-cell-user="props">
            <q-td :props="props">
              <div class="user-info">
                <q-avatar
                  v-if="props.row.user && props.row.user.avatar"
                  :src="props.row.user.avatar.startsWith('http') ? props.row.user.avatar : `http://127.0.0.1:8000${props.row.user.avatar}`"
                  size="32px"
                  class="cursor-pointer"
                  @click="goToPostDetail(props.row.id)"
                >
                  <img :src="props.row.user.avatar.startsWith('http') ? props.row.user.avatar : `http://127.0.0.1:8000${props.row.user.avatar}`" />
                </q-avatar>
                <q-avatar
                  v-else-if="props.row.user"
                  color="primary"
                  text-color="white"
                  size="32px"
                  class="cursor-pointer"
                  @click="goToPostDetail(props.row.id)"
                >
                  {{ props.row.user.username.charAt(0).toUpperCase() }}
                </q-avatar>
                <span class="username">{{ props.row.user ? props.row.user.username : '未知' }}</span>
              </div>
            </q-td>
          </template>

          <template v-slot:body-cell-title="props">
            <q-td :props="props">
              <div class="post-title">{{ props.row.title }}</div>
            </q-td>
          </template>

          <template v-slot:body-cell-stats="props">
            <q-td :props="props">
              <div class="post-stats">
                <span><q-icon name="visibility" size="16px" /> {{ props.row.view_count }}</span>
                <span><q-icon name="chat_bubble_outline" size="16px" /> {{ props.row.reply_count }}</span>
                <span><q-icon name="thumb_up" size="16px" /> {{ props.row.like_count }}</span>
              </div>
            </q-td>
          </template>

          <template v-slot:body-cell-created_at="props">
            <q-td :props="props">
              <div class="post-date">{{ formatDate(props.row.created_at) }}</div>
            </q-td>
          </template>

          <template v-slot:body-cell-actions="props">
            <q-td :props="props">
              <div class="action-buttons">
                <q-btn
                  flat
                  round
                  dense
                  icon="delete"
                  color="negative"
                  @click="confirmDeletePost(props.row)"
                >
                  <q-tooltip>删除帖子</q-tooltip>
                </q-btn>
              </div>
            </q-td>
          </template>
        </q-table>
      </q-card>
    </div>
  </q-page>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useQuasar } from 'quasar'
import { useAuthStore } from 'src/stores/auth-store'
import adminService from 'src/services/admin-service'

const router = useRouter()
const $q = useQuasar()
const authStore = useAuthStore()

const posts = ref([])
const loading = ref(false)
const selectedPosts = ref([])

const columns = [
  { name: 'id', label: 'ID', field: 'id', align: 'center', style: 'width: 60px' },
  { name: 'user', label: '发布者', field: 'user', align: 'left', style: 'width: 150px' },
  { name: 'title', label: '帖子标题', field: 'title', align: 'left' },
  { name: 'stats', label: '统计数据', field: 'stats', align: 'center', style: 'width: 200px' },
  { name: 'created_at', label: '发布时间', field: 'created_at', align: 'center', style: 'width: 150px' },
  { name: 'actions', label: '操作', field: 'actions', align: 'center', style: 'width: 80px' }
]

const loadPosts = async () => {
  loading.value = true
  try {
    const response = await adminService.getPosts()
    posts.value = response.data
  } catch (error) {
    console.error('加载帖子列表失败:', error)
    $q.notify({
      type: 'negative',
      message: '加载帖子列表失败',
      position: 'top'
    })
  } finally {
    loading.value = false
  }
}

const confirmDeletePost = (post) => {
  $q.dialog({
    title: '确认删除',
    message: `确定要删除帖子 "${post.title}" 吗？此操作不可恢复。`,
    cancel: true,
    persistent: true
  }).onOk(async () => {
    try {
      await adminService.deletePost(post.id)
      posts.value = posts.value.filter(p => p.id !== post.id)
      $q.notify({
        type: 'positive',
        message: '帖子删除成功',
        position: 'top'
      })
    } catch (error) {
      console.error('删除帖子失败:', error)
      $q.notify({
        type: 'negative',
        message: '删除帖子失败',
        position: 'top'
      })
    }
  })
}

const formatDate = (dateString) => {
  if (!dateString) return '-'
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const goBack = () => {
  router.push('/admin/dashboard')
}

const goToPostDetail = (postId) => {
  router.push(`/forum/post/${postId}?from=admin`)
}

const confirmBatchDelete = () => {
  const postIds = selectedPosts.value.map(post => post.id)
  
  $q.dialog({
    title: '确认批量删除',
    message: `确定要删除选中的 ${selectedPosts.value.length} 个帖子吗？此操作不可恢复。`,
    cancel: true,
    persistent: true
  }).onOk(async () => {
    try {
      await adminService.batchDeletePosts({ post_ids: postIds })
      posts.value = posts.value.filter(post => !postIds.includes(post.id))
      selectedPosts.value = []
      $q.notify({
        type: 'positive',
        message: '批量删除成功',
        position: 'top'
      })
    } catch (error) {
      console.error('批量删除失败:', error)
      $q.notify({
        type: 'negative',
        message: '批量删除失败',
        position: 'top'
      })
    }
  })
}

onMounted(async () => {
  await authStore.fetchUser()
  if (!authStore.isAdmin) {
    router.push('/')
    return
  }
  loadPosts()
})
</script>

<style scoped>
.admin-posts-page {
  min-height: 100vh;
  background: #f5f5f5;
  padding: 20px;
}

.page-container {
  max-width: 1400px;
  margin: 0 auto;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.header h1 {
  font-size: 28px;
  font-weight: bold;
  color: #333;
  margin: 0;
}

.back-btn {
  min-width: 100px;
}

.batch-actions-card {
  margin-bottom: 20px;
  padding: 15px;
  background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%);
  border-left: 4px solid #1976d2;
}

.batch-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.selected-count {
  font-size: 16px;
  font-weight: 600;
  color: #1976d2;
}

.batch-buttons {
  display: flex;
  gap: 10px;
}

.batch-btn {
  min-width: 100px;
  font-size: 13px;
  border-radius: 4px;
}

.posts-card {
  padding: 20px;
}

.posts-table {
  border-radius: 8px;
  overflow: hidden;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.username {
  font-size: 14px;
  color: #333;
}

.post-title {
  max-width: 400px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: #333;
}

.post-stats {
  display: flex;
  gap: 15px;
  font-size: 14px;
  color: #666;
}

.post-stats span {
  display: flex;
  align-items: center;
  gap: 4px;
}

.post-date {
  font-size: 14px;
  color: #666;
}

.action-buttons {
  display: flex;
  gap: 8px;
  justify-content: center;
}

.cursor-pointer {
  cursor: pointer;
}
</style>
