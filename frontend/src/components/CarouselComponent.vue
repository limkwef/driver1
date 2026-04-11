<template>
  <div class="carousel-container">
    <q-carousel
      v-model="slide"
      transition-prev="slide-right"
      transition-next="slide-left"
      swipeable
      animated
      control-color="white"
      navigation
      padding
      arrows
      wrap
      infinite
      class="bg-transparent carousel"
      height="280px"
      :autoplay="autoplay ? 3000 : false"
      @mouseenter="autoplay = false"
      @mouseleave="autoplay = true"
    >
      <q-carousel-slide
        v-for="(post, index) in posts"
        :key="post.id"
        :name="index"
        class="column no-wrap flex-center carousel-slide"
        @click="goToPost(post.id)"
      >
        <div class="carousel-content" :style="getBackgroundStyle(post)">
          <div class="carousel-overlay">
            <div class="carousel-info">
              <div class="carousel-title">{{ post.title }}</div>
              <div class="carousel-meta">
                <span class="author-info">
                  <q-avatar size="24px" class="author-avatar">
                    <LazyImage v-if="post.author_avatar" :src="getPostUrl(post.author_avatar)" />
                    <q-icon v-else name="person" />
                  </q-avatar>
                  <span class="author-name">{{ post.author_name }}</span>
                </span>
                <span class="stats-info">
                  <q-icon name="visibility" size="16px" />
                  {{ post.view_count }}
                  <q-icon name="thumb_up" size="16px" class="q-ml-sm" />
                  {{ post.like_count }}
                  <q-icon name="chat_bubble" size="16px" class="q-ml-sm" />
                  {{ post.comment_count }}
                </span>
              </div>
            </div>
          </div>
        </div>
      </q-carousel-slide>
    </q-carousel>

    <div v-if="loading" class="loading-container">
      <q-spinner-dots color="primary" size="40px" />
    </div>

    <div v-if="!loading && posts.length === 0" class="empty-container">
      <q-icon name="article" size="48px" color="grey-5" />
      <div class="text-grey-5 q-mt-sm">暂无推荐文章</div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '../services/api-service'
import LazyImage from './LazyImage.vue'

const router = useRouter()
const slide = ref(0)
const autoplay = ref(true)
const posts = ref([])
const loading = ref(true)

const fetchRecommendedPosts = async () => {
  try {
    loading.value = true
    const response = await api.getWithCache('/forum/recommended', {
      params: { limit: 3 }
    })
    posts.value = response.data
  } catch (error) {
    console.error('获取推荐文章失败:', error)
  } finally {
    loading.value = false
  }
}

const API_BASE_URL = 'http://127.0.0.1:8000'

const getBackgroundStyle = (post) => {
  if (post.cover_image) {
    return {
      backgroundImage: `url(${getPostUrl(post.cover_image)})`,
      backgroundSize: 'cover',
      backgroundPosition: 'center'
    }
  }
  return {
    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
  }
}

const getPostUrl = (url) => {
  if (!url) return ''
  if (url.startsWith('http')) return url
  return `${API_BASE_URL}${url}`
}

const goToPost = (postId) => {
  router.push(`/forum/post/${postId}`)
}

onMounted(() => {
  fetchRecommendedPosts()
})
</script>

<style scoped>
.carousel-container {
  width: 100%;
  margin-bottom: 16px;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.carousel {
  border-radius: 12px;
}

.carousel-slide {
  cursor: pointer;
  padding: 0 !important;
}

.carousel-content {
  width: 100%;
  height: 100%;
  border-radius: 12px;
  position: relative;
  overflow: hidden;
}

.carousel-overlay {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  background: linear-gradient(to top, rgba(0, 0, 0, 0.8) 0%, rgba(0, 0, 0, 0.4) 50%, transparent 100%);
  padding: 20px;
  display: flex;
  align-items: flex-end;
}

.carousel-info {
  width: 100%;
  color: white;
}

.carousel-title {
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 8px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
}

.carousel-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 13px;
  opacity: 0.9;
}

.author-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.author-avatar {
  border: 2px solid rgba(255, 255, 255, 0.3);
}

.author-name {
  font-weight: 500;
}

.stats-info {
  display: flex;
  align-items: center;
  gap: 4px;
}

.loading-container,
.empty-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 280px;
  background: #f5f5f5;
  border-radius: 12px;
}

:deep(.q-carousel__navigation-inner) {
  padding-bottom: 8px;
}

:deep(.q-carousel__navigation-icon) {
  color: rgba(255, 255, 255, 0.7);
}

:deep(.q-carousel__navigation-icon--active) {
  color: white;
}

:deep(.q-carousel__arrow) {
  background: rgba(0, 0, 0, 0.3);
  border-radius: 50%;
}

:deep(.q-carousel__arrow:hover) {
  background: rgba(0, 0, 0, 0.5);
}
</style>
