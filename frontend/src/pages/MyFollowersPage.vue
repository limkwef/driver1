<template>
  <q-page class="followers-page">
    <div class="container">
      <div class="header">
        <h1 class="text-h4">我的粉丝</h1>
      </div>

      <div v-if="followers.length === 0" class="empty-state">
        <q-icon name="people" size="64px" color="grey-4" />
        <div class="text-grey q-mt-md">暂无粉丝</div>
      </div>

      <div v-else class="followers-list">
        <q-card
          v-for="user in followers"
          :key="user.id"
          class="follower-card q-mb-md"
        >
          <q-card-section>
            <div class="follower-info">
              <q-avatar size="50px" class="q-mr-md cursor-pointer" @click="goToUserPosts(user.id)">
                <img v-if="user.avatar" :src="getImageUrl(user.avatar)" alt="头像" />
                <q-icon v-else name="person" size="30px" />
              </q-avatar>
              <div class="user-details">
                <div class="username cursor-pointer" @click="goToUserPosts(user.id)">{{ user.username }}</div>
                <div class="name">{{ user.name || '未设置昵称' }}</div>
              </div>
              <q-btn
                :color="isFollowing(user.id) ? 'grey' : 'primary'"
                :label="isFollowing(user.id) ? '已关注' : '关注'"
                :icon="isFollowing(user.id) ? 'check' : 'person_add'"
                size="sm"
                @click="toggleFollow(user.id)"
              />
            </div>
          </q-card-section>
        </q-card>
      </div>
    </div>
  </q-page>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()

const followers = ref([])
const following = ref([])

// 处理图片URL
const getImageUrl = (url) => {
  if (!url) return ''
  if (url.startsWith('http://') || url.startsWith('https://')) {
    return url
  }
  return 'http://127.0.0.1:8000' + url
}

// 获取粉丝列表
const fetchFollowers = async () => {
  try {
    const response = await axios.get('/forum/my/followers')
    followers.value = response.data
  } catch (error) {
    console.error('获取粉丝列表失败:', error)
  }
}

// 获取关注列表
const fetchFollowing = async () => {
  try {
    const response = await axios.get('/forum/my/following')
    following.value = response.data
  } catch (error) {
    console.error('获取关注列表失败:', error)
  }
}

// 检查是否已关注
const isFollowing = (userId) => {
  return following.value.some(user => user.id === userId)
}

// 切换关注状态
const toggleFollow = async (userId) => {
  try {
    await axios.post(`/forum/users/${userId}/follow`)
    // 重新获取关注列表
    await fetchFollowing()
  } catch (error) {
    console.error('操作失败:', error)
  }
}

// 跳转到用户帖子页面
const goToUserPosts = (userId) => {
  router.push(`/forum/user/${userId}`)
}

// 初始化
onMounted(async () => {
  await fetchFollowers()
  await fetchFollowing()
})
</script>

<style scoped>
.followers-page {
  padding: 20px;
}

.container {
  max-width: 800px;
  margin: 0 auto;
}

.header {
  margin-bottom: 20px;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
}

.followers-list {
  max-width: 600px;
  margin: 0 auto;
}

.follower-card {
  transition: transform 0.2s, box-shadow 0.2s;
}

.follower-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.follower-info {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.user-details {
  flex: 1;
  min-width: 0;
}

.username {
  font-weight: 600;
  font-size: 16px;
  margin-bottom: 4px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.name {
  font-size: 14px;
  color: #666;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

@media (max-width: 768px) {
  .followers-page {
    padding: 10px;
  }
  
  .follower-info {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .user-details {
    margin: 10px 0;
    width: 100%;
  }
  
  .q-btn {
    align-self: flex-end;
    margin-top: 10px;
  }
}
</style>
