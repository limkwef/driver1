<template>
  <q-page class="post-detail-page">
    <div class="post-detail-container">
      <!-- 返回按钮 -->
      <q-btn
        flat
        icon="arrow_back"
        :label="fromAdmin ? '返回帖子管理' : '返回论坛'"
        color="primary"
        class="q-mb-md"
        @click="goBack"
      />

      <!-- 加载中 -->
      <div v-if="loading" class="loading-state">
        <q-spinner size="40px" color="primary" />
        <div class="q-mt-md">加载中...</div>
      </div>

      <!-- 帖子内容 -->
      <template v-else-if="post">
        <q-card class="post-card">
          <q-card-section>
            <div class="post-header">
              <q-avatar size="50px" class="q-mr-md cursor-pointer" @click="goToUserPosts(post.user.id)">
                <img v-if="post.user.avatar" :src="getImageUrl(post.user.avatar)" alt="用户头像" />
                <q-icon v-else name="person" size="30px" />
              </q-avatar>
              <div class="post-meta">
                <div class="post-author cursor-pointer" @click="goToUserPosts(post.user.id)">{{ post.user.username }}</div>
                <div class="post-time">{{ formatTime(post.created_at) }}</div>
              </div>
              <q-chip
                size="sm"
                :color="getCategoryColor(post.category_id)"
                text-color="white"
              >
                {{ getCategoryName(post.category_id) }}
              </q-chip>

              <!-- 关注按钮 -->
              <q-btn
                v-if="isLoggedIn && !isPostAuthor"
                :color="isFollowing ? 'grey' : 'primary'"
                :label="isFollowing ? '已关注' : '关注'"
                :icon="isFollowing ? 'check' : 'person_add'"
                size="sm"
                class="q-ml-sm"
                @click="toggleFollow"
              />

              <!-- 操作按钮 -->
              <q-btn
                v-if="isPostAuthor"
                flat
                round
                icon="more_vert"
                class="q-ml-sm"
              >
                <q-menu>
                  <q-list style="min-width: 100px">
                    <q-item clickable v-close-popup @click="editPost">
                      <q-item-section>编辑</q-item-section>
                    </q-item>
                    <q-item clickable v-close-popup @click="deletePost">
                      <q-item-section class="text-negative">删除</q-item-section>
                    </q-item>
                  </q-list>
                </q-menu>
              </q-btn>
            </div>
          </q-card-section>

          <q-card-section>
            <h1 class="post-title">{{ post.title }}</h1>
            
            <!-- 新格式：内容块 -->
            <div v-if="post.content_blocks && post.content_blocks.length > 0" class="post-content-blocks">
              <div
                v-for="(block, index) in sortedContentBlocks"
                :key="`post-block-${index}-${block.type}`"
                class="content-block"
              >
                <div v-if="block.type === 'text'" class="text-block" v-html="block.content.replace(/\n/g, '<br>')">
                </div>
                <div v-else-if="block.type === 'image'" class="image-block q-mt-md q-mb-md">
                  <q-img
                    :src="getMediaUrl(block.content)"
                    class="post-image cursor-pointer"
                    @click="previewMedia(getMediaUrl(block.content), block.type)"
                  />
                </div>
                <div v-else-if="block.type === 'video'" class="video-block q-mt-md q-mb-md">
                  <video
                    :src="getMediaUrl(block.content)"
                    controls
                    class="post-video"
                  >
                    您的浏览器不支持视频播放。
                  </video>
                </div>
              </div>
            </div>
            
            <!-- 旧格式：兼容旧数据 -->
            <div v-else class="post-content" v-html="post.content.replace(/\n/g, '<br>')"></div>

            <!-- 旧格式图片：兼容旧数据 -->
            <div v-if="(!post.content_blocks || post.content_blocks.length === 0) && post.images && post.images.length > 0" class="post-images q-mt-md">
              <q-img
                v-for="(image, index) in post.images"
                :key="`post-img-${index}`"
                :src="getImageUrl(image)"
                class="post-image cursor-pointer"
                @click="previewImage(getImageUrl(image))"
              />
            </div>
          </q-card-section>

          <q-card-section class="post-actions">
            <q-btn
              flat
              :color="post.isLiked ? 'primary' : 'grey'"
              :icon="post.isLiked ? 'thumb_up' : 'thumb_up_off_alt'"
              :label="post.like_count"
              @click="toggleLikePost"
            />
            <q-btn
              flat
              color="grey"
              icon="chat_bubble_outline"
              :label="post.reply_count"
              @click="scrollToCommentInput"
            />
            <q-btn
              flat
              color="grey"
              icon="visibility"
              :label="post.view_count"
            />
          </q-card-section>
        </q-card>

        <!-- 评论区域 -->
        <div class="comments-section q-mt-lg">
          <div class="comments-header">
            <h3 class="comments-title">评论 ({{ comments.length }})</h3>
          </div>

          <!-- 评论列表 -->
          <div class="comments-list">
            <div
              v-for="comment in comments"
              :key="comment.id"
              class="comment-item"
            >
              <q-card class="comment-card">
                <q-card-section>
                  <div class="comment-header">
                    <q-avatar size="36px" class="q-mr-sm cursor-pointer" @click="goToUserPosts(comment.user.id)">
                      <img v-if="comment.user.avatar" :src="getImageUrl(comment.user.avatar)" alt="用户头像" />
                      <q-icon v-else name="person" size="20px" />
                    </q-avatar>
                    <div class="comment-meta">
                      <div class="comment-author cursor-pointer" @click="goToUserPosts(comment.user.id)">{{ comment.user.username }}</div>
                      <div class="comment-time">{{ formatTime(comment.created_at) }}</div>
                    </div>

                    <!-- 评论操作 -->
                    <q-btn
                      v-if="isCommentAuthor(comment)"
                      flat
                      round
                      dense
                      icon="delete"
                      color="negative"
                      size="sm"
                      class="q-ml-auto"
                      @click="deleteComment(comment.id)"
                    />
                  </div>

                  <div class="comment-content q-mt-sm">{{ comment.content }}</div>

                  <!-- 评论图片 -->
                  <div v-if="comment.images && comment.images.length > 0" class="comment-images q-mt-sm">
                    <q-img
                      v-for="(image, index) in comment.images"
                      :key="`comment-${comment.id}-img-${index}`"
                      :src="getImageUrl(image)"
                      class="comment-image cursor-pointer"
                      @click="previewImage(getImageUrl(image))"
                    />
                  </div>

                  <div class="comment-actions q-mt-sm">
                    <q-btn
                      flat
                      dense
                      size="sm"
                      :color="comment.isLiked ? 'primary' : 'grey'"
                      :icon="comment.isLiked ? 'thumb_up' : 'thumb_up_off_alt'"
                      :label="comment.like_count"
                      @click="toggleLikeComment(comment)"
                    />
                    <q-btn
                      flat
                      dense
                      size="sm"
                      color="grey"
                      icon="reply"
                      label="回复"
                      @click="replyToComment(comment)"
                    />
                  </div>
                </q-card-section>

                <!-- 回复列表 -->
                <q-card-section v-if="comment.replies && comment.replies.length > 0" :key="`replies-${comment.id}`" class="replies-section">
                  <div
                    v-for="reply in comment.replies"
                    :key="`reply-${reply.id}`"
                    class="reply-item"
                  >
                    <div class="reply-header">
                      <q-avatar size="24px" class="q-mr-xs">
                        <img v-if="reply.user.avatar" :src="getImageUrl(reply.user.avatar)" alt="用户头像" />
                        <q-icon v-else name="person" size="14px" />
                      </q-avatar>
                      <span class="reply-author">{{ reply.user.username }}</span>
                      <span class="reply-time">{{ formatTime(reply.created_at) }}</span>
                      <q-btn
                        v-if="isReplyAuthor(reply)"
                        flat
                        round
                        dense
                        icon="delete"
                        color="negative"
                        size="xs"
                        class="q-ml-auto"
                        @click="deleteComment(reply.id)"
                      />
                    </div>
                    <div class="reply-content">
                      <span class="reply-to">回复 @{{ comment.user.username }}:</span>
                      {{ reply.content }}
                    </div>
                  </div>
                </q-card-section>
              </q-card>
            </div>
          </div>

          <!-- 空评论状态 -->
          <div v-if="comments.length === 0" class="empty-comments">
            <q-icon name="chat_bubble_outline" size="48px" color="grey-4" />
            <div class="text-grey q-mt-sm">暂无评论，快来发表第一条评论吧！</div>
          </div>

          <!-- 评论输入框 -->
          <q-card v-if="isLoggedIn" class="comment-form">
            <q-card-section>
              <q-input
                v-model="newComment.content"
                label="写下你的评论..."
                type="textarea"
                outlined
                rows="2"
                dense
              />

              <!-- 回复提示 -->
              <div v-if="newComment.parent_id" class="reply-hint q-mt-sm">
                <q-chip
                  removable
                  @remove="cancelReply"
                  color="primary"
                  text-color="white"
                  size="sm"
                >
                  回复评论
                </q-chip>
              </div>

              <!-- 评论图片上传 -->
              <div class="image-upload q-mt-sm" v-if="newComment.images.length > 0">
                <div class="image-preview-list">
                  <div
                    v-for="(image, index) in newComment.images"
                    :key="`new-comment-img-${index}`"
                    class="image-preview-item"
                  >
                    <img :src="image" alt="preview" />
                    <q-btn
                      icon="close"
                      size="sm"
                      color="negative"
                      round
                      dense
                      class="delete-btn"
                      @click="removeCommentImage(index)"
                    />
                  </div>
                </div>
              </div>

              <div class="row justify-between q-mt-sm">
                <q-btn
                  flat
                  icon="add_photo_alternate"
                  label="添加图片"
                  @click="triggerCommentFileInput"
                  :disable="newComment.images.length >= 3"
                  size="sm"
                />
                <input
                  ref="commentFileInput"
                  type="file"
                  accept="image/*"
                  multiple
                  style="display: none"
                  @change="handleCommentImageUpload"
                />
                <q-btn
                  color="primary"
                  label="发表评论"
                  :loading="submittingComment"
                  :disable="!newComment.content.trim() || submittingComment"
                  @click="submitComment"
                  size="sm"
                />
              </div>
            </q-card-section>
          </q-card>
        </div>
      </template>

      <!-- 帖子不存在 -->
      <div v-else class="not-found">
        <q-icon name="error_outline" size="64px" color="grey-4" />
        <div class="text-h6 q-mt-md">帖子不存在或已被删除</div>
        <q-btn
          color="primary"
          :label="fromAdmin ? '返回帖子管理' : '返回论坛'"
          class="q-mt-md"
          @click="goBack"
        />
      </div>
    </div>

    <!-- 图片预览对话框 -->
    <q-dialog v-model="showImagePreview" no-focus>
      <q-card style="width: 90vw; max-width: 800px; max-height: 90vh">
        <q-card-section class="row items-center">
          <div class="text-h6">图片预览</div>
          <q-space />
          <q-btn icon="close" flat round dense v-close-popup />
        </q-card-section>
        <q-card-section class="flex flex-center" style="min-height: 50vh">
          <div class="relative" :style="{ transform: `rotate(${rotation}deg) scale(${scale})` }">
            <img :src="previewImageUrl" style="max-width: 100%; max-height: 40vh" class="rounded" />
          </div>
        </q-card-section>
        <q-card-section>
          <div class="flex justify-center gap-4">
            <q-btn
              icon="rotate_left"
              label="左转"
              @click="rotateLeft"
            />
            <q-btn
              icon="rotate_right"
              label="右转"
              @click="rotateRight"
            />
            <q-btn
              icon="zoom_in"
              label="放大"
              @click="zoomIn"
            />
            <q-btn
              icon="zoom_out"
              label="缩小"
              @click="zoomOut"
            />
            <q-btn
              icon="refresh"
              label="重置"
              @click="resetImage"
            />
          </div>
        </q-card-section>
      </q-card>
    </q-dialog>

    <!-- 编辑帖子对话框 -->
    <q-dialog v-model="showEditDialog" persistent no-focus>
      <q-card style="min-width: 500px; max-width: 90vw">
        <q-card-section>
          <div class="text-h6">编辑帖子</div>
        </q-card-section>
        <q-card-section>
          <q-form @submit="submitEdit">
            <!-- 板块选择 -->
            <div class="q-mb-md">
              <div class="text-subtitle2 q-mb-sm">选择板块</div>
              <div class="category-tags">
                <q-chip
                  v-for="category in categories"
                  :key="category.id"
                  :color="editingPost.category_id === category.id ? getCategoryColor(category.id) : 'grey-1'"
                  :text-color="editingPost.category_id === category.id ? 'white' : 'dark'"
                  clickable
                  :selected="editingPost.category_id === category.id"
                  @click="editingPost.category_id = category.id"
                  class="q-mr-sm q-mb-sm"
                >
                  <q-icon :name="getCategoryIcon(category.id)" class="q-mr-xs" />
                  {{ category.name }}
                </q-chip>
              </div>
              <div v-if="!editingPost.category_id" class="text-red-500 text-sm q-mt-xs">
                请选择板块
              </div>
            </div>

            <!-- 标题输入 -->
            <q-input
              v-model="editingPost.title"
              label="标题"
              outlined
              dense
              required
              class="q-mb-md"
              :rules="[val => val && val.length >= 2 || '标题至少2个字符', val => val && val.length <= 50 || '标题不能超过50个字符']"
              :maxlength="50"
            >
              <template v-slot:append>
                <span :class="{ 'text-red-500': editingPost.title.length > 50 }">
                  {{ editingPost.title.length }}/50
                </span>
              </template>
            </q-input>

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
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useQuasar } from 'quasar'
import { useAuthStore } from 'src/stores/auth-store'
import axios from 'axios'
import ContentEditor from 'src/components/ContentEditor.vue'

// 后端基础URL
const API_BASE_URL = 'http://127.0.0.1:8000'

// 处理媒体URL
const getMediaUrl = (url) => {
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

// 处理图片URL（保持兼容）
const getImageUrl = (url) => {
  return getMediaUrl(url)
}

const route = useRoute()
const router = useRouter()
const $q = useQuasar()
const authStore = useAuthStore()

const postId = computed(() => route.params.id)
const isLoggedIn = computed(() => authStore.isAuthenticated)
const currentUser = computed(() => authStore.user)
const fromAdmin = computed(() => route.query.from === 'admin')

const post = ref(null)
const comments = ref([])
const loading = ref(false)
const submittingComment = ref(false)

const newComment = ref({
  content: '',
  images: [],
  parent_id: null
})

const commentFileInput = ref(null)
const showImagePreview = ref(false)
const previewImageUrl = ref('')
const rotation = ref(0)
const scale = ref(1)
const isFollowing = ref(false)

// 编辑帖子相关
const showEditDialog = ref(false)
const editingPost = ref({
  id: null,
  title: '',
  content: '',
  category_id: null,
  images: [],
  content_blocks: []
})
const saving = ref(false)
const categories = ref([])

const isPostAuthor = computed(() => {
  return post.value && currentUser.value && post.value.user_id === currentUser.value.id
})

// 排序后的内容块
const sortedContentBlocks = computed(() => {
  if (!post.value || !post.value.content_blocks) return []
  return [...post.value.content_blocks].sort((a, b) => (a.order || 0) - (b.order || 0))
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

// 图片操作方法
const rotateLeft = () => {
  rotation.value = (rotation.value - 90 + 360) % 360
}

const rotateRight = () => {
  rotation.value = (rotation.value + 90) % 360
}

const zoomIn = () => {
  scale.value = Math.min(scale.value + 0.1, 3)
}

const zoomOut = () => {
  scale.value = Math.max(scale.value - 0.1, 0.5)
}

const resetImage = () => {
  rotation.value = 0
  scale.value = 1
}

const isCommentAuthor = (comment) => {
  return currentUser.value && comment.user_id === currentUser.value.id
}

const isReplyAuthor = (reply) => {
  return currentUser.value && reply.user_id === currentUser.value.id
}

const fetchPostDetail = async () => {
  try {
    const response = await axios.get(`/forum/posts/${postId.value}`)
    post.value = response.data
    // 从 localStorage 读取点赞状态
    const likedPosts = JSON.parse(localStorage.getItem('likedPosts') || '[]')
    if (post.value) {
      post.value.isLiked = likedPosts.includes(post.value.id)
      // 标记帖子为已读
      if (isLoggedIn.value && !post.value.is_read) {
        try {
          await axios.post(`/forum/posts/${postId.value}/read`)
          post.value.is_read = true
        } catch (error) {
          console.error('标记已读失败:', error)
        }
      }
      // 检查关注状态
      await checkFollowStatus()
    }
  } catch (error) {
    console.error('获取帖子详情失败:', error)
    post.value = null
  }
}

const fetchComments = async () => {
  try {
    const response = await axios.get(`/forum/posts/${postId.value}/comments`)
    comments.value = response.data.items
  } catch (error) {
    console.error('获取评论失败:', error)
  }
}

const submitComment = async () => {
  if (!newComment.value.content.trim() || submittingComment.value) return

  submittingComment.value = true
  try {
    await axios.post(`/forum/posts/${postId.value}/comments`, {
      content: newComment.value.content,
      images: newComment.value.images,
      parent_id: newComment.value.parent_id
    })

    $q.notify({
      type: 'positive',
      message: '评论发表成功！'
    })

    // 重置评论表单
    newComment.value = {
      content: '',
      images: [],
      parent_id: null
    }

    // 刷新评论列表
    fetchComments()

    // 更新帖子回复数
    if (post.value) {
      post.value.reply_count += 1
    }
  } catch (error) {
    console.error('发表评论失败:', error)
    $q.notify({
      type: 'negative',
      message: error.response?.data?.detail || '发表评论失败'
    })
  } finally {
    submittingComment.value = false
  }
}

const toggleLikePost = async () => {
  try {
    const response = await axios.post(`/forum/posts/${postId.value}/like`)
    post.value.like_count = response.data.like_count
    post.value.isLiked = response.data.liked

    // 保存点赞状态到 localStorage
    const likedPosts = JSON.parse(localStorage.getItem('likedPosts') || '[]')
    if (response.data.liked) {
      if (!likedPosts.includes(post.value.id)) {
        likedPosts.push(post.value.id)
      }
    } else {
      const index = likedPosts.indexOf(post.value.id)
      if (index > -1) {
        likedPosts.splice(index, 1)
      }
    }
    localStorage.setItem('likedPosts', JSON.stringify(likedPosts))

    $q.notify({
      type: 'positive',
      message: response.data.liked ? '点赞成功' : '取消点赞'
    })
  } catch (error) {
    console.error('点赞失败:', error)
    $q.notify({
      type: 'negative',
      message: '点赞失败'
    })
  }
}

const toggleLikeComment = async (comment) => {
  try {
    const response = await axios.post(`/forum/comments/${comment.id}/like`)
    comment.like_count = response.data.like_count
    comment.isLiked = response.data.liked
  } catch (error) {
    console.error('点赞评论失败:', error)
  }
}

const deletePost = async () => {
  $q.dialog({
    title: '确认删除',
    message: '确定要删除这个帖子吗？删除后无法恢复。',
    cancel: true,
    persistent: true
  }).onOk(async () => {
    try {
      await axios.delete(`/forum/posts/${postId.value}`)
      $q.notify({
        type: 'positive',
        message: '帖子删除成功'
      })
      router.push('/forum')
    } catch (error) {
      console.error('删除帖子失败:', error)
      $q.notify({
        type: 'negative',
        message: '删除帖子失败'
      })
    }
  })
}

const deleteComment = async (commentId) => {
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
      fetchComments()

      // 更新帖子回复数
      if (post.value && post.value.reply_count > 0) {
        post.value.reply_count -= 1
      }
    } catch (error) {
      console.error('删除评论失败:', error)
      $q.notify({
        type: 'negative',
        message: '删除评论失败'
      })
    }
  })
}

const replyToComment = (comment) => {
  newComment.value.parent_id = comment.id
  newComment.value.content = `@${comment.user.username} `
  // 滚动到评论输入框
  scrollToCommentInput()
}

const scrollToCommentInput = () => {
  document.querySelector('.comment-form')?.scrollIntoView({ behavior: 'smooth', block: 'center' })
}

const cancelReply = () => {
  newComment.value.parent_id = null
  newComment.value.content = ''
}

// 检查是否已关注
const checkFollowStatus = async () => {
  if (!isLoggedIn.value || !post.value) return
  
  try {
    const response = await axios.get('/forum/my/following')
    const followingIds = response.data.map(user => user.id)
    isFollowing.value = followingIds.includes(post.value.user.id)
  } catch (error) {
    console.error('检查关注状态失败:', error)
  }
}

// 切换关注状态
const toggleFollow = async () => {
  if (!isLoggedIn.value || !post.value) {
    $q.notify({
      type: 'warning',
      message: '请先登录'
    })
    return
  }
  
  try {
    const response = await axios.post(`/forum/users/${post.value.user.id}/follow`)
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

const editPost = () => {
  if (!post.value) return
  
  editingPost.value = {
    id: post.value.id,
    title: post.value.title,
    content: post.value.content,
    category_id: post.value.category_id,
    images: post.value.images || [],
    content_blocks: post.value.content_blocks || []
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
    // 构建符合后端API要求的数据结构
    const submitData = {
      title: editingPost.value.title,
      content: editingPost.value.content,
      category_id: editingPost.value.category_id,
      content_blocks: editingPost.value.content_blocks || []
    }
    
    // 移除空值字段
    Object.keys(submitData).forEach(key => {
      if (submitData[key] === null || submitData[key] === undefined || submitData[key] === '') {
        delete submitData[key]
      }
    })
    
    await axios.put(`/forum/posts/${editingPost.value.id}`, submitData)
    $q.notify({
      type: 'positive',
      message: '帖子编辑成功！'
    })
    showEditDialog.value = false
    // 重新获取帖子详情
    fetchPostDetail()
  } catch (error) {
    console.error('编辑帖子失败:', error)
    
    // 提供更详细的错误信息
    let errorMessage = '编辑帖子失败'
    if (error.response?.status === 422) {
      errorMessage = '数据验证失败：请检查必填字段是否填写完整'
    } else if (error.response?.data?.detail) {
      errorMessage = error.response.data.detail
    }
    
    $q.notify({
      type: 'negative',
      message: errorMessage
    })
  } finally {
    saving.value = false
  }
}

const triggerCommentFileInput = () => {
  commentFileInput.value.click()
}

const handleCommentImageUpload = async (event) => {
  const files = event.target.files
  if (!files || files.length === 0) return

  // 检查总数量限制
  if (newComment.value.images.length + files.length > 3) {
    $q.notify({
      type: 'warning',
      message: '评论最多只能上传3张图片'
    })
    return
  }

  const formData = new FormData()
  for (let i = 0; i < files.length; i++) {
    formData.append('files', files[i])
  }

  try {
    const response = await axios.post('/forum/upload/multiple', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })

    response.data.images.forEach(img => {
      newComment.value.images.push(img.url)
    })

    $q.notify({
      type: 'positive',
      message: `成功上传 ${response.data.count} 张图片`
    })
  } catch (error) {
    console.error('上传图片失败:', error)
    $q.notify({
      type: 'negative',
      message: '上传图片失败'
    })
  }

  event.target.value = ''
}

const removeCommentImage = (index) => {
  newComment.value.images.splice(index, 1)
}

const previewImage = (url) => {
  previewImageUrl.value = url
  // 重置图片状态
  resetImage()
  showImagePreview.value = true
}

const previewMedia = (url, type) => {
  if (type === 'image') {
    // 图片预览
    previewImage(url)
  } else if (type === 'video') {
    // 视频预览，直接在新窗口打开
    window.open(url, '_blank')
  }
}

const goBack = () => {
  // 检查是否来自管理页面
  const fromAdmin = route.query.from === 'admin'
  if (fromAdmin) {
    router.push('/admin/posts')
  } else {
    router.push('/forum')
  }
}

const goToUserPosts = (userId) => {
  router.push(`/forum/user/${userId}`)
}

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

const getCategoryName = (categoryId) => {
  const names = {
    1: '经验分享',
    2: '求助问答',
    3: '考试交流'
  }
  return names[categoryId] || '未知板块'
}

const getCategoryColor = (categoryId) => {
  const colors = ['primary', 'secondary', 'accent']
  return colors[categoryId % colors.length] || 'primary'
}

const getCategoryIcon = (categoryId) => {
  const icons = {
    1: 'article', // 科目一
    2: 'directions_car', // 科目二
    3: 'directions', // 科目三
    4: 'assignment', // 科目四
    5: 'forum' // 学车交流
  }
  return icons[categoryId] || 'category'
}

onMounted(() => {
  fetchPostDetail()
  fetchComments()
  fetchCategories()
})
</script>

<style scoped>
.post-detail-page {
  padding: 20px;
  max-width: 800px;
  margin: 0 auto;
}

.post-detail-container {
  width: 100%;
}

.loading-state,
.not-found,
.empty-comments {
  text-align: center;
  padding: 60px 20px;
}

.post-card {
  margin-bottom: 20px;
}

.post-header {
  display: flex;
  align-items: center;
}

.post-meta {
  flex: 1;
}

.post-author {
  font-size: 16px;
  font-weight: 500;
  color: #333;
}

.post-time {
  font-size: 13px;
  color: #999;
}

.post-title {
  font-size: 22px;
  font-weight: 600;
  margin: 0 0 15px 0;
  color: #333;
  line-height: 1.4;
}

.post-content {
  font-size: 16px;
  line-height: 1.8;
  color: #444;
  white-space: pre-wrap;
}

.post-images {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.post-image {
  width: 200px;
  height: 200px;
  object-fit: cover;
  border-radius: 8px;
}

.post-video {
  max-width: 100%;
  max-height: 400px;
  border-radius: 8px;
}

.post-actions {
  display: flex;
  gap: 20px;
  padding-top: 15px;
  border-top: 1px solid #eee;
}

.comments-section {
  margin-top: 30px;
}

.comments-header {
  margin-bottom: 20px;
}

.comments-title {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
}

.comment-form-card {
  background-color: #f8f9fa;
}

.reply-hint {
  display: flex;
  align-items: center;
}

.comment-item {
  margin-bottom: 15px;
}

.comment-card {
  background-color: #fff;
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
  color: #333;
}

.comment-time {
  font-size: 12px;
  color: #999;
}

.comment-content {
  font-size: 15px;
  line-height: 1.6;
  color: #444;
  white-space: pre-wrap;
}

.comment-images {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.comment-image {
  width: 100px;
  height: 100px;
  object-fit: cover;
  border-radius: 6px;
}

.comment-actions {
  display: flex;
  gap: 15px;
}

.replies-section {
  background-color: #f8f9fa;
  padding: 15px;
  margin-top: 10px;
}

.reply-item {
  padding: 10px 0;
  border-bottom: 1px solid #eee;
}

.reply-item:last-child {
  border-bottom: none;
}

.reply-header {
  display: flex;
  align-items: center;
  margin-bottom: 5px;
}

.reply-author {
  font-weight: 500;
  color: #333;
  margin-right: 10px;
}

.reply-time {
  font-size: 12px;
  color: #999;
}

.reply-content {
  font-size: 14px;
  color: #555;
}

.reply-to {
  color: #999;
  margin-right: 5px;
}

.image-upload {
  border: 1px dashed #ccc;
  border-radius: 8px;
  padding: 10px;
}

.image-preview-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.image-preview-item {
  position: relative;
  width: 60px;
  height: 60px;
  border-radius: 6px;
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

.comment-form {
  margin-top: 20px;
  border-top: 1px solid #e0e0e0;
  box-shadow: 0 -2px 10px rgba(0, 0, 0, 0.1);
}

.post-detail-container {
  padding-bottom: 20px;
}

.category-tags {
  display: flex;
  flex-wrap: wrap;
  margin-bottom: 8px;
}

.category-tags .q-chip {
  transition: all 0.3s ease;
  border: 2px solid transparent;
}

.category-tags .q-chip:hover {
  transform: translateY(-2px);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

.category-tags .q-chip.selected {
  border: 2px solid currentColor;
  box-shadow: 0 0 0 2px #fff, 0 2px 8px rgba(0, 0, 0, 0.2);
  transform: translateY(-2px);
}

/* 未选中标签的样式 */
.category-tags .q-chip:not(.selected) {
  border: 2px solid #e0e0e0;
}

.category-tags .q-chip:not(.selected):hover {
  border-color: #bdbdbd;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}
</style>
