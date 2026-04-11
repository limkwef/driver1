<template>
  <q-page class="following-page">
    <div class="container">
      <!-- 页面标题 -->
      <div class="page-header">
        <q-btn
          flat
          icon="arrow_back"
          label="返回"
          color="primary"
          class="q-mb-md"
          @click="goBack"
        />
        <h1 class="page-title">我的关注</h1>
      </div>

      <!-- 关注的用户列表 -->
      <div>
        <div v-if="loading" class="loading">
          <q-spinner size="40px" color="primary" />
          <div class="text-grey q-mt-sm">加载中...</div>
        </div>

        <div v-else-if="followingUsers.length === 0" class="empty-state">
          <q-icon name="people" size="64px" color="grey-4" />
          <div class="text-grey q-mt-md">还没有关注任何用户</div>
        </div>

        <div v-else class="users-list">
          <q-card
            v-for="user in followingUsers"
            :key="user.id"
            class="user-card q-mb-md cursor-pointer"
            @click="goToUserPosts(user.id)"
          >
            <q-card-section>
              <div class="user-info">
                <q-avatar size="60px" class="q-mr-md">
                  <img v-if="user.avatar" :src="getImageUrl(user.avatar)" alt="用户头像" />
                  <q-icon v-else name="person" size="32px" />
                </q-avatar>
                <div class="user-details">
                  <div class="user-name">{{ user.username }}</div>
                </div>
                <q-btn
                  flat
                  color="negative"
                  label="取消关注"
                  size="sm"
                  @click.stop="unfollowUser(user.id)"
                />
              </div>
            </q-card-section>
          </q-card>
        </div>
      </div>
    </div>
  </q-page>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useQuasar } from 'quasar'
import axios from 'axios'

const router = useRouter()
const $q = useQuasar()

const followingUsers = ref([])
const loading = ref(false)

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

// 获取关注的用户列表
const fetchFollowingUsers = async () => {
  loading.value = true
  try {
    const response = await axios.get('/forum/my/following')
    followingUsers.value = response.data
  } catch (error) {
    console.error('获取关注列表失败:', error)
    $q.notify({
      type: 'negative',
      message: '获取关注列表失败'
    })
  } finally {
    loading.value = false
  }
}

// 取消关注
const unfollowUser = async (userId) => {
  $q.dialog({
    title: '确认取消关注',
    message: '确定要取消关注该用户吗？',
    cancel: true,
    persistent: true
  }).onOk(async () => {
    try {
      await axios.post(`/forum/users/${userId}/follow`)
      $q.notify({
        type: 'positive',
        message: '取消关注成功'
      })
      fetchFollowingUsers()
    } catch (error) {
      console.error('取消关注失败:', error)
      $q.notify({
        type: 'negative',
        message: '取消关注失败'
      })
    }
  })
}

// 跳转到用户帖子页面
const goToUserPosts = (userId) => {
  router.push(`/forum/user/${userId}`)
}

// 返回
const goBack = () => {
  router.back()
}

// 初始化
onMounted(async () => {
  await fetchFollowingUsers()
})
</script>

<style scoped>
.following-page {
  padding: 20px;
}

.container {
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

.users-list {
  max-width: 600px;
  margin: 0 auto;
}

.user-card {
  transition: transform 0.2s, box-shadow 0.2s;
}

.user-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.user-info {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.user-details {
  flex: 1;
}

.user-name {
  font-size: 18px;
  font-weight: 500;
  margin-bottom: 4px;
}

@media (max-width: 768px) {
  .following-page {
    padding: 10px;
  }
  
  .user-info {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .user-info .q-btn {
    margin-top: 12px;
  }
}
</style>